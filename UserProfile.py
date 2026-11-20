import DB

def get_num_collections(target_user):
    num_collections = DB.execute_query('SELECT COUNT(*) FROM "collection" WHERE "owner_username" = %s;', (target_user, ), one=True)
    if num_collections is not None:
        return num_collections[0]
    else:
        return 0

def get_num_followers(target_user):
    num_followers = DB.execute_query('SELECT COUNT(*) FROM "follows" WHERE "following_username" = %s;', (target_user, ), one=True)
    if num_followers is not None:
        return num_followers[0]
    else:
        return 0

def get_num_following(target_user):
    num_following = DB.execute_query('SELECT COUNT(*) FROM "follows" WHERE "follower_username" = %s;', (target_user, ), one=True)
    if num_following is not None:
        return num_following[0]
    else:
        return 0

def get_user_top_ten(target_user):
    top_ten = DB.execute_query('SELECT b.title, AVG(r.stars) AS rating FROM ( SELECT DISTINCT isbn FROM "reading_session" WHERE "username" = %s) s '
                               'INNER JOIN "book" b ON s.isbn = b.isbn INNER JOIN "ratings" r ON r.isbn = b.isbn '
                               'GROUP BY b.isbn, b.title ORDER BY rating DESC LIMIT 10; ',(target_user,))
    if top_ten is not None:
        return top_ten
    else:
        return ()