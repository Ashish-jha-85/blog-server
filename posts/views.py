from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from .models import Post, PostImage
from .serializers import PostSerializer
from django.contrib.auth import get_user_model

User = get_user_model()


# 1. GET /blogs/ (get all blogs)
class BlogListView(APIView):
    def get(self, request):
        posts = Post.objects.all().order_by('-created_at')
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)


# 2. GET /blogs/<id>/ (get single blog with author name)
class BlogDetailView(APIView):
    def get(self, request, id):
        post = get_object_or_404(Post, id=id)
        serializer = PostSerializer(post)
        return Response(serializer.data)


# 3. GET /users/<user_id>/blogs/
class UserBlogsView(APIView):
    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        posts = Post.objects.filter(author=user)
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)
    
    def post(self, request, user_id):
        # Ensure user is only allowed to create for their own ID
        if request.user.id != user_id:
            return Response({"detail": "You can only create posts for your own account."}, status=403)

        title = request.data.get("title")
        content = request.data.get("content")
        images = request.FILES.getlist("images")

        if not title or not content:
            return Response({"detail": "Title and content are required."}, status=400)

        # Create the post
        post = Post.objects.create(title=title, content=content, author=request.user)

        # Save images
        for img in images:
            PostImage.objects.create(post=post, image=img)

        serializer = PostSerializer(post)
        return Response(serializer.data, status=201)
    

# 4. CRUD: GET/PUT/DELETE - /users/<user_id>/blogs/<blog_id>/
class BlogCRUDView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, user_id, blog_id):
        return get_object_or_404(Post, id=blog_id, author__id=user_id)

    def get(self, request, user_id, blog_id):
        post = self.get_object(user_id, blog_id)
        serializer = PostSerializer(post)
        return Response(serializer.data)

    def put(self, request, user_id, blog_id):
        post = self.get_object(user_id, blog_id)

        # Check if the request user is the owner
        if request.user.id != post.author.id:
            return Response({"detail": "Not allowed"}, status=403)

        serializer = PostSerializer(post, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()

            # Check if any new images are uploaded
            new_images = request.FILES.getlist('images')

            if new_images:
                # Delete existing images
                post.images.all().delete()

                # Save new images
                for image in new_images:
                    PostImage.objects.create(post=post, image=image)

            return Response(serializer.data, status=200)

        return Response(serializer.errors, status=400)

    def delete(self, request, user_id, blog_id):
        post = self.get_object(user_id, blog_id)
        if request.user.id != post.author.id:
            return Response({"detail": "Not allowed"}, status=403)
        post.delete()
        return Response({"detail": "Deleted successfully"}, status=204)
