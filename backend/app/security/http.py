"""Bound bodies before JSON parsing; never inspect/log body content."""
from starlette.responses import JSONResponse


class BodyLimitMiddleware:
    def __init__(self, app, maximum=16384):
        self.app, self.maximum = app, maximum

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)

        async def secure_send(message):
            if message['type'] == 'http.response.start':
                message['headers'] = list(message.get('headers', [])) + [
                    (b'cache-control', b'no-store'), (b'x-content-type-options', b'nosniff'),
                    (b'x-frame-options', b'DENY'), (b'referrer-policy', b'no-referrer')]
            await send(message)

        if scope['method'] not in ('POST','PATCH','PUT'):
            return await self.app(scope, receive, secure_send)
        body = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            chunk = message.get('body', b'')
            if len(body) + len(chunk) > self.maximum:
                return await JSONResponse({'code':'BODY_TOO_LARGE','message':'Request body exceeds16KiB.'}, status_code=413)(scope, receive, secure_send)
            body.extend(chunk)
            if not message.get('more_body'):
                break
        media_type = dict(scope['headers']).get(b'content-type', b'').split(b';',1)[0].strip().lower()
        if body and media_type != b'application/json':
            return await JSONResponse({'code':'UNSUPPORTED_MEDIA_TYPE','message':'Use application/json for request bodies.'}, status_code=415)(scope, receive, secure_send)
        replayed = False

        async def replay():
            nonlocal replayed
            if not replayed:
                replayed = True
                return {'type':'http.request', 'body':bytes(body), 'more_body':False}
            return await receive()
        return await self.app(scope, replay, secure_send)
