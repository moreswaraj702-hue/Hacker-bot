import hashlib


_query_cache = {}


def make_cache_key(query):
    """
    Generate stable cache key.
    """

    return hashlib.md5(
        query.lower().strip().encode()
    ).hexdigest()


def get_cached_response(query):

    key = make_cache_key(query)

    return _query_cache.get(key)


def save_cached_response(query, response):

    key = make_cache_key(query)

    _query_cache[key] = response