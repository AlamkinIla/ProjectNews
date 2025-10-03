from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum
from django.apps import apps


class Author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0)

    def update_rating(self):
        # берём модели через apps, чтобы избежать циклов
        Post = apps.get_model('news', 'Post')
        Comment = apps.get_model('news', 'Comment')

        post_sum = Post.objects.filter(author=self).aggregate(total=Sum('rating'))['total'] or 0
        comment_by_author = Comment.objects.filter(user=self.user).aggregate(total=Sum('rating'))['total'] or 0
        comments_to_posts = Comment.objects.filter(post__author=self).aggregate(total=Sum('rating'))['total'] or 0

        self.rating = post_sum * 3 + comment_by_author + comments_to_posts
        self.save()

    def __str__(self):
        return self.user.username


class Category(models.Model):
    name = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return self.name


class Post(models.Model):
    ARTICLE = 'AR'
    NEWS = 'NW'
    TYPES = [
        (ARTICLE, 'Статья'),
        (NEWS, 'Новость'),
    ]

    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    type = models.CharField(max_length=2, choices=TYPES, default=ARTICLE)
    created = models.DateTimeField(auto_now_add=True)
    categories = models.ManyToManyField(Category, through='PostCategory')
    title = models.CharField(max_length=255)
    text = models.TextField()
    rating = models.IntegerField(default=0)

    def like(self):
        self.rating = (self.rating or 0) + 1
        self.save()

    def dislike(self):
        self.rating = (self.rating or 0) - 1
        self.save()

    def preview(self):
        return (self.text[:124] + '...') if self.text else '...'

    def __str__(self):
        return f'{self.title} ({self.get_type_display()})'


class PostCategory(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.post.title} → {self.category.name}'


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    rating = models.IntegerField(default=0)

    def like(self):
        self.rating = (self.rating or 0) + 1
        self.save()

    def dislike(self):
        self.rating = (self.rating or 0) - 1
        self.save()

    def __str__(self):
        return f'Comment by {self.user.username} on {self.post.title}'
# Create your models here.
