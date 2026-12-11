import asyncio
from collections.abc import Iterable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, ClassVar, Literal
from datetime import datetime

from aiosqlite import Cursor, Row, connect

from config import DATA_DIR

_DBPATH = DATA_DIR / "database.db"

def _serialize(value: int|str|datetime) -> int|str:
	if isinstance(value, datetime):
		return value.isoformat(sep=" ")
	return value

class _table(Enum):
	@dataclass(slots = True)
	class JOIN:
		table1: _table
		table2: _table
		type: Literal["INNER", "LEFT", "CROSS"] = "LEFT"

		def generate(self, *added_tables: str):
			a, b = self.table1, self.table2

			ta, tb = type(a), type(b)
			if not (
				(b.value in tb.__pkeys__ and ta.__fkeys__.get(a.value) is tb)
				or (a.value in ta.__pkeys__ and tb.__fkeys__.get(b.value) is ta)
			):
				raise ValueError(f"There is no documented connection between {a} and {b}")

			on = f"{a} = {b}"

			if a.t() in added_tables:
				return f"{self.type} JOIN {b.t()} ON ({on})"
			if b.t() in added_tables:
				return f"{self.type} JOIN {a.t()} ON ({on})"
			raise ValueError(f"Neither {a.t()} nor {b.t()} is in the FROM clause")

	@dataclass(slots = True)
	class ORDER:
		column: _table
		direction: Literal["asc", "desc"] = "asc"

		def generate(self):
			return f"{self.column} {self.direction}"

	__table__: ClassVar[str]
	__pkeys__: ClassVar[tuple[str, ...]] = ()
	__fkeys__: ClassVar[dict[str, type[_table]]] = {}

	@classmethod
	def t(cls) -> str:
		return cls.__table__

	def __str__(self) -> str:
		return f"{self.__table__}.{self.value}"

	def order(self, direction: Literal["asc", "desc"]):
		return type(self).ORDER(self, direction)

	@classmethod
	async def SELECT(
		cls,
		*fields:_table,
		JOINS: Iterable[JOIN] | None = None,
		DISTINCT: bool = False,
		WHERE: str | None = None,
		GROUP_BY: _table | None = None,
		HAVING: str | None = None,
		ORDER_BY: Iterable[ORDER] | ORDER | None = None,
		LIMIT: int = -1,
		cursor: Cursor | None = None,
		params: Iterable[Any] | None = None
	) -> list[Row]:
		if cursor is None:
			async with transaction() as cur:
				return await cls.SELECT(
					*fields,
					JOINS=JOINS,
					DISTINCT=DISTINCT,
					WHERE=WHERE,
					GROUP_BY=GROUP_BY,
					HAVING=HAVING,
					ORDER_BY=ORDER_BY,
					LIMIT=LIMIT,
					cursor=cur,
					params=params
				)
		JOINS = list(JOINS or [])
		QUERY = [
			"SELECT"
		]
		if DISTINCT:
			QUERY.append("DISTINCT")
		QUERY.append(",".join(str(i) for i in fields) if len(fields) > 0 else "*")

		#region FROM
		QUERY.append("FROM")
		if len(JOINS) == 0:
			table = cls.t()
			QUERY.append(table)
			for field in fields:
				if field.t() != table:
					raise ValueError(f"Table for field '{field}' is not table '{table}'")
		else:
			tables = set([cls.t()])
			QUERY.append(cls.t())
			for join in JOINS:
				if not isinstance(join, cls.JOIN):
					raise TypeError(f"Invalid table type '{type(join)}' given")

				QUERY.append(join.generate(*list(tables)))
				tables.add(join.table1.t())
				tables.add(join.table2.t())

			for field in fields:
				if field.t() not in tables:
					raise ValueError(f"Table for field '{field}' is not in the FROM clause")
		#endregion
		#region WHERE
		if WHERE is not None:
			QUERY.append(f"WHERE {WHERE}")
		#endregion
		#region GROUP BY
		if GROUP_BY is not None:
			QUERY.append(f"GROUP BY {GROUP_BY}")
			if HAVING is not None:
				QUERY.append(f"HAVING {HAVING}")
		elif HAVING is not None:
			raise ValueError("'HAVING' provided with no 'GROUP_BY'")
		#endregion
		#region ORDER BY
		if isinstance(ORDER_BY, cls.ORDER):
			QUERY.append(f"ORDER BY {ORDER_BY.generate()}")
		elif isinstance(ORDER_BY, Iterable):
			order_by_list = []
			for col in ORDER_BY:
				if not isinstance(col, cls.ORDER):
					raise ValueError(f"Invalid ORDER_BY value type '{type(ORDER_BY)}' given")
				order_by_list.append(col.generate())
			QUERY.append(f"ORDER BY {",".join(order_by_list)}")
		elif ORDER_BY is not None:
			raise ValueError(f"Invalid ORDER_BY type '{type(ORDER_BY)}' given")
		#endregion
		#region LIMIT
		if LIMIT != -1:
			QUERY.append(f"LIMIT {LIMIT}")
		#endregion

		cur = await cursor.execute(" ".join(QUERY) + ";", params)
		return list(await cur.fetchall())

	@classmethod
	async def INSERT(
		cls,
		fields: dict[_table, int|str|datetime],
		cursor: Cursor | None = None
	) -> int | None:
		if cursor is None:
			async with transaction() as cur:
				return await cls.INSERT(fields, cursor=cur)
		QUERY = [
			f"INSERT INTO {cls.t()}",
			f"({','.join(i.value for i in fields)})",
			f"VALUES ({','.join('?' for _ in fields)})"
		]
		cur = await cursor.execute(" ".join(QUERY) + ";", tuple(_serialize(v) for v in fields.values()))
		return cur.lastrowid

	@classmethod
	async def UPDATE(
		cls,
		fields: dict[_table, int|str|datetime],
		WHERE: str | None = None,
		cursor: Cursor | None = None,
		params: Iterable[Any] | None = None
	) -> int:
		if cursor is None:
			async with transaction() as cur:
				return await cls.UPDATE(fields, WHERE=WHERE, cursor=cur, params=params)
		QUERY = [
			f"UPDATE {cls.t()}",
			f"SET {','.join(f'{i.value} = ?' for i in fields)}"
		]
		if WHERE is not None:
			QUERY.append(f"WHERE {WHERE}")

		bindings = tuple(_serialize(v) for v in fields.values())
		if params is not None:
			bindings += tuple(params)
		cur = await cursor.execute(" ".join(QUERY) + ";", bindings)
		return cur.rowcount

	@classmethod
	async def DELETE(
		cls,
		WHERE: str | None = None,
		cursor: Cursor | None = None,
		params: Iterable[Any] | None = None
	) -> int:
		if cursor is None:
			async with transaction() as cur:
				return await cls.DELETE(
					WHERE=WHERE,
					cursor=cur,
					params=params
				)
		QUERY = [f"DELETE FROM {cls.t()}"]
		if WHERE is not None:
			QUERY.append(f"WHERE {WHERE}")
		cur = await cursor.execute(" ".join(QUERY) + ";", params)
		return cur.rowcount

_transaction_lock: asyncio.Lock = asyncio.Lock()
@asynccontextmanager
async def transaction():
	# SQLite does not support simultaneous connections
	async with _transaction_lock:
		con = await connect(_DBPATH)
		con.row_factory = Row
		await con.execute("PRAGMA foreign_keys = ON")

		try:
			cur = await con.cursor()
			try:
				yield cur
				await con.commit()
			except Exception:
				await con.rollback()
				raise
			finally:
				await cur.close()
		finally:
			await con.close()

async def init_db() -> None:
	schema = (Path(__file__).parent / "schema.sql").read_text(encoding = "utf-8")
	async with _transaction_lock:
		con = await connect(_DBPATH)
		try:
			await con.executescript(schema)
			await con.commit()
		finally:
			await con.close()
