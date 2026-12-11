from database.connection import _table, transaction as transaction

#region Base
class articles(_table):
	id = "articleID"
	views = "views"
	title = "title"
	summary = "summary"

	__table__ = "articles"
	__pkeys__ = (id,)
class users(_table):
	id = "userID"
	username = "username"
	email = "email"
	password_hash = "password_hash"
	allowed = "allowed"
	verified_email = "verified_email"
	admin = "admin"
	created_at = "created_at"
	updated_at = "updated_at"

	__table__ = "users"
	__pkeys__ = (id,)
class categories(_table):
	id = "categoryID"
	name = "name"

	__table__ = "categories"
	__pkeys__ = (id,)
class portals(_table):
	id = "portalID"
	domain = "domain"
	name = "name"
	icon = "icon"

	__table__ = "portals"
	__pkeys__ = (id,)
#endregion
#region Article
class article_categories(_table):
	category_id = "categoryID"
	article_id = "articleID"

	__table__ = "article_categories"
	__pkeys__ = (category_id, article_id)
	__fkeys__ = {
		category_id: categories,
		article_id: articles,
	}
class article_media(_table):
	id = "imageID"
	path = "path"
	alt = "alt"
	title = "title"

	__table__ = "article_media"
	__pkeys__ = (id,)
class article_attachments(_table):
	article_id = "articleID"
	attachment_id = "attachmentID"

	__table__ = "article_attachments"
	__pkeys__ = (article_id, attachment_id)
	__fkeys__ = {
		attachment_id: article_media,
		article_id: articles,
	}
class article_comments(_table):
	comment_id = "commentID"
	reply_to = "replyTo"
	article_id = "articleID"
	user_id = "userID"
	comment = "comment"
	timestamp = "timestamp"
	edited_at = "edited_at"

	__table__ = "article_comments"
	__pkeys__ = (comment_id,)
	__fkeys__ = {
		article_id: articles,
		user_id: users,
	}
article_comments.__fkeys__[article_comments.reply_to.value] = article_comments
class article_ratings(_table):
	user_id = "userID"
	article_id = "articleID"
	rating = "rating"

	__table__ = "article_ratings"
	__pkeys__ = (user_id, article_id)
	__fkeys__ = {
		user_id: users,
		article_id: articles,
	}
class authors(_table):
	author_id = "authorID"
	name = "name"
	portal_id = "portalID"

	__table__ = "authors"
	__pkeys__ = (author_id,)
	__fkeys__ = {
		portal_id: portals,
	}
class external_articles(_table):
	id = "articleID"
	url = "url"
	portal_id = "portalID"
	author_id = "authorID"
	created_at = "created_at"

	__table__ = "external_articles"
	__pkeys__ = (id,)
	__fkeys__ = {
		portal_id: portals,
		author_id: authors,
	}
class external_article_versions(_table):
	article_id = "articleID"
	version = "version"
	title = "title"
	summary = "summary"
	bias = "bias"
	content = "content"
	content_hash = "content_hash"
	parsed_at = "parsed_at"
	published_at = "published_at"
	created_at = "created_at"

	__table__ = "external_article_versions"
	__pkeys__ = (article_id, version)
	__fkeys__ = {
		article_id: external_articles,
	}
class article_connections(_table):
	internal_id = "internalID"
	external_id = "externalID"

	__table__ = "article_connections"
	__pkeys__ = (internal_id, external_id)
	__fkeys__ = {
		internal_id: articles,
		external_id: external_articles,
	}
#endregion
#region User
class logs(_table):
	id = "logID"
	user_id = "userID"
	url = "url"
	timestamp = "timestamp"

	__table__ = "logs"
	__pkeys__ = (id,)
	__fkeys__ = {
		user_id: users,
	}
class user_sessions(_table):
	session_id = "sessionID"
	user_id = "userID"
	user_agent = "user_agent"
	ip_address = "IP_address"
	allowed = "allowed"
	created_at = "created_at"
	last_used_at = "last_used_at"

	__table__ = "user_sessions"
	__pkeys__ = (session_id,)
	__fkeys__ = {
		user_id: users,
	}
class user_remember(_table):
	session_id = "sessionID"
	user_id = "userID"
	token = "token"

	__table__ = "user_remember"
	__pkeys__ = (session_id,)
	__fkeys__ = {
		session_id: user_sessions,
		user_id: users,
	}
class user_pw_reset(_table):
	id = "resetID"
	user_id = "userID"
	used = "used"
	created_at = "created_at"

	__table__ = "user_pw_reset"
	__pkeys__ = (id,)
	__fkeys__ = {
		user_id: users,
	}
class user_favorites(_table):
	article_id = "articleID"
	user_id = "userID"

	__table__ = "user_favorites"
	__pkeys__ = (article_id, user_id)
	__fkeys__ = {
		article_id: articles,
		user_id: users,
	}
class user_email_verification(_table):
	id = "verificationID"
	user_id = "userID"
	used = "used"
	created_at = "created_at"

	__table__ = "user_email_verification"
	__pkeys__ = (id,)
	__fkeys__ = {
		user_id: users,
	}
class user_history(_table):
	user_id = "userID"
	article_id = "articleID"
	viewed_at = "viewed_at"

	__table__ = "user_history"
	__pkeys__ = (user_id, article_id)
	__fkeys__ = {
		user_id: users,
		article_id: articles,
	}
#endregion
