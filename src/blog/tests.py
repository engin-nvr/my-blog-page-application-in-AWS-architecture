from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Post


class BlogTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user('author', password='pw')
        self.other = User.objects.create_user('other', password='pw')
        self.post = Post.objects.create(title='Hello', content='text', author=self.author, status='p')
        self.url = reverse('blog:detail', args=[self.post.slug])

    def test_register_login_and_create_post(self):
        password = 'a-Long-pass-123'
        self.client.post(reverse('register'), {
            'username': 'new', 'email': 'new@example.com', 'password1': password, 'password2': password})
        self.assertTrue(self.client.login(username='new', password=password))
        self.client.post(reverse('blog:create'), {
            'title': 'x' * 100, 'content': 'text', 'category': 'i', 'status': 'p'})
        self.assertEqual(Post.objects.filter(author__username='new').count(), 1)
        self.assertContains(self.client.get(reverse('blog:list')), 'Hello')

    def test_comment_needs_login_and_text(self):
        self.client.post(self.url, {'content': 'hi'})
        self.assertEqual(self.post.comment_count(), 0)
        self.client.force_login(self.other)
        self.client.post(self.url, {'content': ''})
        self.assertEqual(self.post.comment_count(), 0)
        self.client.post(self.url, {'content': 'hi'})
        self.client.force_login(self.author)
        self.assertContains(self.client.get(self.url), 'Comment by other')

    def test_draft_is_visible_to_author_only(self):
        Post.objects.update(status='d')
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_only_author_can_update_and_delete(self):
        self.client.force_login(self.other)
        self.client.post(reverse('blog:update', args=[self.post.slug]), {
            'title': 'hacked', 'content': 'x', 'category': 'i', 'status': 'p'})
        self.client.post(reverse('blog:delete', args=[self.post.slug]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Hello')
        self.client.force_login(self.author)
        self.client.post(reverse('blog:delete', args=[self.post.slug]))
        self.assertFalse(Post.objects.exists())

    def test_profile_needs_login(self):
        self.assertRedirects(self.client.get(reverse('profile')), '/users/login/?next=/users/profile/')
