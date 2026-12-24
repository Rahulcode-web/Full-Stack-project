
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import RegisterForm, LoginForm,UserUpdateForm, ProfileUpdateForm, PostForm
from .models import Profile, Post,Comment,Follow,Like
from django.contrib.auth.models import User
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import CommentForm
from django.db.models import Q



# Home Page

@login_required
def home(request):

    # Show own posts and posts from followed users
    posts = Post.objects.filter(
        Q(user=request.user) |
        Q(user__followers__follower=request.user)
    ).select_related(
        'user',
        'user__profile'
    ).prefetch_related(
        'likes',
        'comments__user'
    ).order_by('-created_at').distinct()

    # Get posts liked by the logged-in user
    liked_post_ids = set(
        Like.objects.filter(
            user=request.user
        ).values_list('post_id', flat=True)
    )

    context = {
        'posts': posts,
        'liked_post_ids': liked_post_ids,
    }

    return render(request, 'social/home.html', context)

# User Registration
def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            Profile.objects.get_or_create(user=user)

            messages.success(
                request,
                "Account created successfully! Please login."
            )

            return redirect('login')

    else:
        form = RegisterForm()

    return render(
        request,
        'social/register.html',
        {'form': form}
    )


# User Login
def user_login(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(
            request=request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()

            login(request, user)

            messages.success(
                request,
                f"Welcome {user.username}!"
            )

            return redirect('home')

    else:
        form = LoginForm(request=request)

    return render(
        request,
        'social/login.html',
        {'form': form}
    )


# User Logout
@login_required
@require_POST
def user_logout(request):

    logout(request)

    messages.success(
        request,
        "You have logged out successfully."
    )

    return redirect('login')

# User Profile Page
@login_required
def profile(request, username):

    profile_user = get_object_or_404(
        User,
        username=username
    )

    user_profile, created = Profile.objects.get_or_create(
        user=profile_user
    )

    posts = profile_user.posts.all().prefetch_related(
        'likes'
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    total_posts = posts.count()

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    liked_post_ids = set(
        Like.objects.filter(
            user=request.user
        ).values_list('post_id', flat=True)
    )

    context = {
        'profile_user': profile_user,
        'user_profile': user_profile,
        'posts': posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'total_posts': total_posts,
        'is_following': is_following,
        'liked_post_ids': liked_post_ids,
    }

    return render(
        request,
        'social/profile.html',
        context
    )
    posts = profile_user.posts.all().prefetch_related(
    'likes'
).order_by('-created_at')

liked_post_ids = set(
    Like.objects.filter(
        
    ).values_list('post_id', flat=True)
)

# Edit Profile
@login_required
def edit_profile(request):

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        user_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=user_profile
        )

        if user_form.is_valid() and profile_form.is_valid():

            user_form.save()
            profile_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully!"
            )

            return redirect(
                'profile',
                username=request.user.username
            )

    else:

        user_form = UserUpdateForm(
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            instance=user_profile
        )

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(
        request,
        'social/edit_profile.html',
        context
    )

# Create New Post
@login_required
def create_post(request):

    if request.method == 'POST':

        form = PostForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            post = form.save(commit=False)

            post.user = request.user

            post.save()

            messages.success(
                request,
                "Your post has been published successfully!"
            )

            return redirect('home')

    else:

        form = PostForm()

    return render(
        request,
        'social/create_post.html',
        {'form': form}
    )

# Edit Existing Post
@login_required
def edit_post(request, post_id):

    post = get_object_or_404(
        Post,
        id=post_id,
        user=request.user
    )
    user=request.user

    if request.method == 'POST':

        form = PostForm(
            request.POST,
            request.FILES,
            instance=post
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Post updated successfully!"
            )

            return redirect(
                'profile',
                username=request.user.username
            )

    else:

        form = PostForm(instance=post)

    return render(
        request,
        'social/edit_post.html',
        {'form': form, 'post': post}
    )


# Delete Existing Post
@login_required
@require_POST
def delete_post(request, post_id):

    post = get_object_or_404(
        Post,
        id=post_id,
        user=request.user
    )

    username = request.user.username

    post.delete()

    messages.success(
        request,
        "Post deleted successfully!"
    )

    return redirect(
        'profile',
        username=username
    )
@login_required
@require_POST
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    like = Like.objects.filter(
        post=post,
        user=request.user
    )

    if like.exists():
        # Already liked: Unlike
        like.delete()
    else:
        # Not liked: Like
        Like.objects.get_or_create(
            post=post,
            user=request.user
        )

    # Return to the page from which the user clicked Like
    next_url = request.POST.get('next', '')

    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()}
    ):
        return redirect(next_url)

    return redirect('home')
@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.user = request.user
        comment.save()

        messages.success(request, "Comment added successfully!")

    else:
        messages.error(request, "Please enter a valid comment.")

    next_url = request.POST.get('next', '')

    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()}
    ):
        return redirect(next_url)

    return redirect('home')
@login_required
@require_POST
def delete_comment(request, comment_id):
    comment = get_object_or_404(
        Comment,
        id=comment_id,
        user=request.user
    )

    comment.delete()

    messages.success(request, "Comment deleted successfully!")

    next_url = request.POST.get('next', '')

    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()}
    ):
        return redirect(next_url)

    return redirect('home')
@login_required
@require_POST
def follow_user(request, username):

    user_to_follow = get_object_or_404(
        User,
        username=username
    )

    if request.user != user_to_follow:

        Follow.objects.get_or_create(
            follower=request.user,
            following=user_to_follow
        )

        messages.success(
            request,
            f"You are now following {username}."
        )

    return redirect('profile', username=username)
    #unfollow feature
@login_required
@require_POST
def unfollow_user(request, username):

    user_to_unfollow = get_object_or_404(
        User,
        username=username
    )

    Follow.objects.filter(
        follower=request.user,
        following=user_to_unfollow
    ).delete()

    messages.success(
        request,
        f"You unfollowed {username}."
    )

    return redirect('profile', username=username)

@login_required
def search_users(request):

    query = request.GET.get('q', '').strip()

    users = User.objects.none()

    if query:
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(
            id=request.user.id
        ).order_by('username')[:30]

    context = {
        'query': query,
        'users': users,
    }

    return render(request, 'social/search_results.html', context)
