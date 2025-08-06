# accounts/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class LoginView(APIView):
    def post(self, request):
        email = request.data.get("email")

        if not email:
            return Response({"error": "Email is required"}, status=400)

        user, created = User.objects.get_or_create(
            email=email,
            defaults={"username": email}
        )

        refresh = RefreshToken.for_user(user)
        token = str(refresh.access_token)

        return Response({
            "message": "User created" if created else "User exists",
            "user": {
                "user_id": user.id,
                "username": user.username,
                "email": user.email
            },
            "token": token
        })
