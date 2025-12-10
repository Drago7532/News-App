from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.utils.translation import gettext_lazy as _

# Create your models here.
ROLE_CHOICES = (
    ('reader', 'Reader'),
    ('editor', 'Editor'),
    ('journalist', 'Journalist'),
)

class Publisher(models.Model):
    """
    Represents a news publisher/organization.

    A publisher may employ multiple journalists and editors, and can produce
    both articles and newsletters.

    Attributes:
        name (str): The name of the publisher.
        journalists (ManyToManyField): Journalists associated with this publisher.
        editors (ManyToManyField): Editors responsible for approving content.
        description (str): Optional description or profile about the publisher.
    """
    name = models.CharField(max_length=255)
    journalists = models.ManyToManyField(
        'CustomUser',
        blank=True,
        related_name='publishers_journalists')
    editors = models.ManyToManyField('CustomUser', blank=True, related_name='editor_publisher')
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        """
        Returns the string representation of the publisher.

        Returns:
            str: The name of the publisher.
        """
        return self.name


class CustomUser(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.

    Adds role-based functionality and additional relationship fields depending
    on whether the user is a reader, journalist, or editor.

    Roles:
        - reader: Can subscribe to publishers and journalists.
        - journalist: Can publish articles and newsletters.
        - editor: Approves content for publishers.

    Attributes:
        role (str): The user's role (reader/editor/journalist).

        subscribed_publishers (ManyToManyField):
            Publishers the reader is subscribed to.

        subscribed_journalists (ManyToManyField):
            Journalists the reader follows.

        published_articles (ManyToManyField):
            Articles authored by the journalist.

        published_newsletters (ManyToManyField):
            Newsletters authored by the journalist.
    """
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Fields for Readers
    subscribed_publishers = models.ManyToManyField(Publisher, blank=True, related_name='subscribed_readers')
    subscribed_journalists = models.ManyToManyField('self', blank=True, symmetrical=False, related_name='reader_followers')

    # Fields for Journalists
    published_articles = models.ManyToManyField('Article', blank=True, related_name='journalist_article')
    published_newsletters = models.ManyToManyField('Newsletter', blank=True, related_name='journalist_newsletters')

    def save(self, *args, **kwargs):
        """
        Saves the user instance and enforces role-based data consistency.

        Ensures:
            - Readers cannot have published content.
            - Journalists cannot have subscription relationships.

        Args:
            *args: Positional arguments passed to the superclass save().
            **kwargs: Keyword arguments passed to the superclass save().
        """
        # Save first to ensure the object has an ID
        super().save(*args, **kwargs)

        # Ensure readers/journalists fields are mutually exclusive
        if self.role == 'journalist':
            self.subscribed_publishers.clear()
            self.subscribed_journalists.clear()
        elif self.role == 'reader':
            self.published_articles.clear()
            self.published_newsletters.clear()



class Article(models.Model):
    """
        Represents an article written by a journalist and published by a publisher.

        Articles must be approved by an editor before appearing in public feeds
        and subscription views.

        Attributes:
            title (str): The headline of the article.
            content (str): Full article body text.
            created_at (datetime): Timestamp when the article was created.
            updated_at (datetime): Timestamp when the article was last updated.
            approved_by_editor (bool): Whether an editor has approved the article.
            publisher (Publisher): The publisher responsible for the article.
            author (CustomUser): The journalist who wrote the article.
        """

    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    approved_by_editor = models.BooleanField(default=False)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name='articles')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='articles_authored')

    def __str__(self):
        """
        Returns the string representation of the article.

        Returns:
            str: The article title.
        """
        return self.title


class Newsletter(models.Model):
    """
    Represents a newsletter written by a journalist for a publisher.

    Newsletters also require editor approval before being visible to users.

    Attributes:
        title (str): The title of the newsletter.
        content (str): Newsletter content text.
        created_at (datetime): When the newsletter was created.
        publisher (Publisher): Publisher responsible for the newsletter.
        author (CustomUser): Journalist who authored the newsletter.
        approved_by_editor (bool): Whether the newsletter has been approved.
    """
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name='newsletters')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='newsletters_authored')
    approved_by_editor = models.BooleanField(default=False)

    def __str__(self):
        """
        Returns the string representation of the newsletter.

        Returns:
            str: The newsletter title.
        """
        return self.title
