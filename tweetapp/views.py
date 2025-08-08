from django.shortcuts import render
from .models import Tweet, Profile, Like, Comment
from .forms import TweetForm, UserRegistrationForm
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.views import LoginView
from django.views.decorators.http import require_http_methods, require_POST
from django.http import JsonResponse
from django.db.models import Count

# Create your views here.
def index(request):
    return render(request, 'index.html')

def tweet_list(request):
    tweets = Tweet.objects.all().order_by('-created_at')
    return render(request, 'tweet_list.html', {'tweets': tweets})

@login_required
def tweet_create(request):
    if request.method == 'POST':
        form = TweetForm(request.POST, request.FILES)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = request.user  #.profile # Assuming user is authenticated and has a profile
            tweet.save()
            return redirect('tweet_list')
    else:
        form = TweetForm()
    return render(request, 'tweet_form.html', {'form': form})


@login_required
def tweet_edit(request, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id, user=request.user)  # Assuming user is authenticated and has a profile
    # Ensure the tweet belongs to the user
    if request.method == 'POST':
        form = TweetForm(request.POST, request.FILES, instance=tweet)
        if form.is_valid():
            form.save(commit= False)
            tweet.user = request.user  # Assuming user is authenticated and has a profile
            tweet.save()
            return redirect('tweet_list')
    else:
        form = TweetForm(instance=tweet)
    return render(request, 'tweet_form.html', {'form': form})


@login_required
def tweet_delete(request, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id, user=request.user)  # Assuming user is authenticated and has a profile
    if request.method == 'POST':
        tweet.delete()
        return redirect('tweet_list')
    return render(request, 'tweet_confirm_delete.html', {'tweet': tweet})

def tweet_detail(request, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    return render(request, 'tweet_detail.html', {'tweet': tweet})


def user_registration(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            # Optionally, you can log the user in after registration
            login(request, user)
            return redirect('tweet_list')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'


@csrf_protect
@require_http_methods(["GET", "POST"])
def user_login(request):
    # Redirect authenticated users
    if request.user.is_authenticated:
        messages.info(request, "You're already logged in!")
        return redirect('/tweet')  # Change 'home' to your desired landing page
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Set session expiry based on "remember me"
            if request.POST.get('remember_me'):
                # Session expires after 2 weeks (in seconds)
                request.session.set_expiry(1209600)
                messages.success(request, f"Welcome back, {user.username}! You'll stay logged in for 2 weeks.")
            else:
                # Session expires when browser closes
                request.session.set_expiry(0)
                messages.success(request, f"Welcome back, {user.username}!")
            
            # Redirect to 'next' parameter or home
            next_url = request.GET.get('next', '/tweet')
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    
    # For GET requests or failed login
    context = {
        'next': request.GET.get('next', ''),
        'hide_login_link': True  # Useful if you have login link in nav
    }
    return render(request, 'registration/login.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def user_logout(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('tweet_list')


# Toggle like functionality is from here ----
@login_required
@require_POST
def like_tweet(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)
    like, created = Like.objects.get_or_create(user=request.user, tweet=tweet)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    
    return JsonResponse({
    'status': 'liked' if liked else 'unliked',
    'liked': liked,
    'count': tweet.like_count()
    })

    """
    return JsonResponse({
    'status': 'liked' if liked else 'unliked',
        'count': tweet.like_count()
    })
    """

"""@login_required
@require_POST
def toggle_like(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)
    like, created = Like.objects.get_or_create(user=request.user, tweet=tweet)
    
    #if not created:
        #like.delete()
        #return JsonResponse({'status': 'unliked', 'count': tweet.like_count()})
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    return JsonResponse({'status': liked, 
                         'count': tweet.like_count()})"""


def tweet_detail(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)
    return render(request, 'tweet_detail.html', {
        'tweet': tweet,
        'user_has_liked': tweet.likes.filter(user=request.user).exists() if request.user.is_authenticated else False
    })

def tweet_list(request):
    # Get all tweets with annotated like counts
    tweets = Tweet.objects.annotate(
        like_count=Count('likes')  # 'likes' is the related_name from Like model
    ).order_by('-created_at')  # Optional: order by newest first
    
    return render(request, 'tweet_list.html', {
        'tweets': tweets,
        'user': request.user  # Pass user for like status checks
    })


"""@login_required
@require_POST
def add_comment(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)
    content = request.POST.get('content', '').strip()
    
    if content:
        Comment.objects.create(user=request.user, tweet=tweet, content=content)
        return JsonResponse({
            'status': 'success',
            'username': request.user.username,
            'content': content,
            'created_at': 'Just now'
        })
    return JsonResponse({'status': 'empty'}, status=400)"""