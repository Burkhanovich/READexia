import uuid


class AnalyticsSessionMiddleware:
    """
    Assigns an anonymous session_id cookie to every visitor.
    Makes request.session_id available to views for analytics logging.
    """

    COOKIE_NAME = "rdx_sid"
    COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # 1 year

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        session_id = request.COOKIES.get(self.COOKIE_NAME)
        if not session_id:
            session_id = uuid.uuid4().hex
        request.session_id = session_id

        response = self.get_response(request)

        if self.COOKIE_NAME not in request.COOKIES:
            response.set_cookie(
                self.COOKIE_NAME,
                session_id,
                max_age=self.COOKIE_MAX_AGE,
                httponly=True,
                samesite="Lax",
            )

        return response
