import asyncio
from collections.abc import Iterable
from contextlib import asynccontextmanager
from dataclasses import dataclass
from enum import Enum
from typing import Any, ClassVar, Literal
from datetime import datetime

from aiosqlite import Cursor, Row, connect

from config import DATA_DIR

_DBPATH = DATA_DIR / "database.db"

class _table(Enum):
	@dataclass(slots = True)
	class JOIN:
		table1: _table
		table2: _table
		type: Literal["INNER", "LEFT", "CROSS"] = "LEFT"

		def generate(self, *added_tables: str):
			a, b = self.table1, self.table2
			if b not in _CONNECTIONS.get(a, ()) and a not in _CONNECTIONS.get(b, ()):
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

	@classmethod
	def t(cls) -> str:
		return cls.__table__

	def __str__(self) -> str:
		return f"{self.__table__}.{self.value}"

	def order(self, direction: Literal["asc", "desc"]):
		return f"{self} {direction}"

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
			for join in JOINS:
				if not isinstance(join, cls.JOIN):
					raise TypeError(f"Invalid table type '{type(join)}' given")

				QUERY.append(join.generate(*list(tables)))
				tables.add(join.table1.t())
				tables.add(join.table2.t())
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
		cursor: Cursor | None = None,
		params: Iterable[Any] | None = None
	) -> int | None:
		if cursor is None:
			async with transaction() as cur:
				return await cls.INSERT(fields, cursor=cur, params=params)
		QUERY = [
			f"INSERT INTO {cls.t()}",
			f"({','.join(str(i) for i in fields)})",
			f"VALUES ({','.join('?' for _ in fields)})"
		]
		cur = await cursor.execute(" ".join(QUERY) + ";", params)
		return cur.lastrowid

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
		QUERY = [
			f"DELETE FROM {cls.t()}",
			f"WHERE {WHERE}"
		]
		cur = await cursor.execute(" ".join(QUERY) + ";", params)
		return cur.rowcount

class dbSchema:
	class articles(_table):
		__table__ = "articles"

		articleID = "articleID"
		views = "views"
		title = "title"
		summary = "summary"
	class categories(_table):
		__table__ = "categories"

		categoryID = "categoryID"
		name = "name"
	class article_categories(_table):
		__table__ = "article_categories"

		categoryID = "categoryID"
		articleID = "articleID"
	class article_attachments(_table):
		__table__ = "article_attachments"

		articleID = "articleID"
		attachmentID = "attachmentID"
	class article_media(_table):
		__table__ = "article_media"

		imageID = "imageID"
		path = "path"
		alt = "alt"
		title = "title"
	class article_comments(_table):
		__table__ = "article_comments"

		commentID = "commentID"
		replyTo = "replyTo"
		articleID = "articleID"
		userID = "userID"
		comment = "comment"
		timestamp = "timestamp"
		edited_at = "edited_at"
	class article_ratings(_table):
		__table__ = "article_ratings"

		userID = "userID"
		articleID = "articleID"
		rating = "rating"
	class portals(_table):
		__table__ = "portals"

		portalID = "portalID"
		domain = "domain"
		name = "name"
		icon = "icon"
	class authors(_table):
		__table__ = "authors"

		authorID = "authorID"
		name = "name"
		portalID = "portalID"
	class external_articles(_table):
		__table__ = "external_articles"

		articleID = "articleID"
		version = "version"
		title = "title"
		summary = "summary"
		bias = "bias"
		content = "content"
		content_hash = "content_hash"
		url = "url"
		parsed_at = "parsed_at"
		published_at = "published_at"
		created_at = "created_at"
		updated_at = "updated_at"
		portalID = "portalID"
		authorID = "authorID"
	class article_connections(_table):
		__table__ = "article_connections"

		internalID = "internalID"
		externalID = "externalID"
	class users(_table):
		__table__ = "users"

		userID = "userID"
		username = "username"
		email = "email"
		password_hash = "password_hash"
		allowed = "allowed"
		verified_email = "verified_email"
		admin = "admin"
		created_at = "created_at"
		updated_at = "updated_at"
	class logs(_table):
		__table__ = "logs"

		logID = "logID"
		userID = "userID"
		url = "url"
		timestamp = "timestamp"
	class user_sessions(_table):
		__table__ = "user_sessions"

		sessionID = "sessionID"
		userID = "userID"
		user_agent = "user-agent"
		IP_address = "IP_address"
		allowed = "allowed"
		created_at = "created_at"
		last_used_at = "last_used_at"
	class user_remember(_table):
		__table__ = "user_remember"

		sessionID = "sessionID"
		userID = "userID"
		token = "token"
	class user_pw_reset(_table):
		__table__ = "user_pw_reset"

		resetID = "resetID"
		userID = "userID"
		used = "used"
		created_at = "created_at"
	class user_favorites(_table):
		__table__ = "user_favorites"

		articleID = "articleID"
		userID = "userID"
	class user_email_verification(_table):
		__table__ = "user_email_verification"

		verificationID = "verificationID"
		userID = "userID"
		used = "used"
		created_at = "created_at"
	class user_history(_table):
		__table__ = "user_history"

		userID = "userID"
		articleID = "articleID"
		viewed_at = "viewed_at"

_CONNECTIONS: dict[ _table, tuple[_table, ...] ] = {
	dbSchema.articles.articleID:
	(
		dbSchema.article_categories.articleID,
		dbSchema.article_attachments.articleID,
		dbSchema.article_comments.articleID,
		dbSchema.article_ratings.articleID,
		dbSchema.article_connections.internalID,
		dbSchema.user_favorites.articleID,
		dbSchema.user_history.articleID
	),
	dbSchema.categories.categoryID:
	(
		dbSchema.article_categories.categoryID,
	),
	dbSchema.article_media.imageID:
	(
		dbSchema.article_attachments.attachmentID,
	),
	dbSchema.article_comments.commentID:
	(
		dbSchema.article_comments.replyTo,
	),
	dbSchema.portals.portalID:
	(
		dbSchema.authors.portalID,
		dbSchema.external_articles.portalID
	),
	dbSchema.authors.authorID:
	(
		dbSchema.external_articles.authorID,
	),
	dbSchema.external_articles.articleID:
	(
		dbSchema.article_connections.externalID,
	),
	dbSchema.users.userID:
	(
		dbSchema.article_ratings.userID,
		dbSchema.article_comments.userID,
		dbSchema.logs.userID,
		dbSchema.user_history.userID,
		dbSchema.user_favorites.userID,
		dbSchema.user_email_verification.userID,
		dbSchema.user_pw_reset.userID,
		dbSchema.user_remember.userID,
		dbSchema.user_sessions.userID
	),
	dbSchema.user_sessions.sessionID:
	(
		dbSchema.user_remember.sessionID,
	)
}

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
