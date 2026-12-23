from urllib.parse import quote


def redis_url(host, port, password, database=0):
    """Build the Redis address for Celery.

    The password is percent-encoded: characters like @ : / # would otherwise break the URL.
    """
    auth = f':{quote(password, safe="")}@' if password else ''
    return f'redis://{auth}{host}:{port}/{database}'
