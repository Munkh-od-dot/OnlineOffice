# import json
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponseRedirect, JsonResponse
# ,JsonResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

from .models import User, UserMemo

import markdown
from django.core.files.storage import FileSystemStorage

import bleach


# Create your views here.

def index(request):
    
    query = request.GET.get('q')  # Get the search query from the request
    if query:
        memos = UserMemo.objects.filter(title__icontains=query)  # Filter memos by title (case-insensitive)
    else:
        memos = UserMemo.objects.all()  # If no query, return all memos
    return render(request, 'memo/index.html', {'memos': memos, 'query': query})


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        
        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "memo/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "memo/login.html")


def logout_view(request):
    
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "memo/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "memo/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "memo/register.html")


@login_required
def user_profile(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    return render(request, "memo/profile.html", {"user": user})
# @login_required
# def user_profile(request):
#     user = request.user  # Get the currently logged-in user
#     return render(request, "memo/profile.html", {"user": user})

@login_required
def add_memo(request):
    if request.method == "POST":
        # Retrieve title, content, and image from POST and FILES data
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")
        
        # Validate the input
        if not title or not content:
            return render(request, "memo/add.html", {
                "error": "Please fill all fields."
            })
        
        # Image validation (optional: you can check file size/type)
        image_url = None
        if image:
            if image.size > 5 * 1024 * 1024:  # Check for file size (5MB limit)
                return render(request, "memo/add.html", {
                    "error": "Image file size is too large. Maximum size is 5MB."
                })
            fs = FileSystemStorage()
            filename = fs.save(image.name, image)
            image_url = fs.url(filename)
        
        # Sanitize and render Markdown to HTML for the content
        allowed_tags = [
            'a', 'b', 'blockquote', 'code', 'em', 'i', 'li', 'ol', 'p', 'pre', 'strong', 'ul', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'
        ]
        sanitized_content = bleach.clean(content, tags=allowed_tags, strip=True)
        content_html = markdown.markdown(sanitized_content)
        
        # Create the memo
        memo = UserMemo.objects.create(
            user=request.user, 
            content=content_html, 
            title=title,
            image=image_url
        )
        
        # Redirect to the index page
        return HttpResponseRedirect(reverse("index"))
    
    # Render the form for GET requests
    return render(request, "memo/add.html")


def memo_detail(request, memo_id):
    """
    View to display the details of a specific memo.
    """
    # Retrieve the memo object using the provided memo_id, or return 404 if not found
    memo = get_object_or_404(UserMemo, id=memo_id)
    
    # Pass the memo object to the template
    return render(request, 'memo/memo_detail.html', {
        'memo': memo,
    })
    
@login_required
def edit_memo(request, memo_id):
    # Retrieve the memo object, ensuring it belongs to the logged-in user
    memo = get_object_or_404(UserMemo, id=memo_id, user=request.user)
    
    if request.method == "POST":
        # Get updated data from the form
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")

        # Validate the input
        if not title or not content:
            return render(request, "memo/edit.html", {
                "error": "Please fill all fields.",
                "memo": memo
            })

        # If there's a new image, handle file storage
        if image:
            if image.size > 5 * 1024 * 1024:  # Check for file size (5MB limit)
                return render(request, "memo/edit.html", {
                    "error": "Image file size is too large. Maximum size is 5MB.",
                    "memo": memo
                })
            fs = FileSystemStorage()
            filename = fs.save(image.name, image)
            memo.image = fs.url(filename)
        
        # Update the memo fields
        memo.title = title
        memo.content = markdown.markdown(content)  # Convert Markdown to HTML
        memo.save()
        
        # Redirect to the memo detail page
        return HttpResponseRedirect(reverse("memo_detail", args=[memo.id]))
    
    # Render the edit form with the existing memo data for GET requests
    return render(request, "memo/edit.html", {"memo": memo})

@login_required
def delete_memo(request, memo_id):
    # Retrieve the memo object, ensuring it belongs to the logged-in user
    memo = get_object_or_404(UserMemo, id=memo_id, user=request.user)
    
    if request.method == "POST":
        # Delete the memo
        memo.delete()
        
        # Redirect to the index page
        return HttpResponseRedirect(reverse("index"))
    
    # Render a confirmation page for GET requests
    return render(request, "memo/delete.html", {"memo": memo})
