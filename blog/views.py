from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from .models import Blog, BlogCategory, Comment


def blog_list(request):
    category_slug = request.GET.get('category')
    blogs = Blog.objects.filter(is_published=True).select_related('author', 'category')

    if category_slug:
        blogs = blogs.filter(category__slug=category_slug)

    categories = BlogCategory.objects.all()
    paginator = Paginator(blogs, 9)
    page = paginator.get_page(request.GET.get('page'))

    collection_items = [
        {'name': b.title, 'title': b.title, 'url': b.get_absolute_url()} for b in page.object_list
    ]
    context = {
        'blogs': page,
        'categories': categories,
        'current_category': category_slug,
        'collection_items': collection_items,
        'breadcrumbs': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Blog', 'url': ''},
        ],
    }
    return render(request, 'blog/blog_list.html', context)


def blog_detail(request, slug):
    blog = get_object_or_404(Blog, slug=slug, is_published=True)
    comments = blog.comments.filter(is_approved=True).select_related('user')
    recent_posts = Blog.objects.filter(is_published=True).exclude(id=blog.id)[:3]

    context = {
        'blog': blog,
        'comments': comments,
        'recent_posts': recent_posts,
        'breadcrumbs': [
            {'title': 'Home', 'url': '/'},
            {'title': 'Blog', 'url': '/blog/'},
            {'title': blog.title, 'url': ''},
        ],
    }
    return render(request, 'blog/blog_detail.html', context)


@login_required
def add_comment(request, slug):
    blog = get_object_or_404(Blog, slug=slug, is_published=True)

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Comment.objects.create(
                blog=blog,
                user=request.user,
                text=text,
            )
            messages.success(request, 'Comment submitted! It will appear after approval.')
        else:
            messages.error(request, 'Comment cannot be empty.')
    return redirect('blog:blog_detail', slug=slug)
