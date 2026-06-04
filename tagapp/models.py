from django.db import models

class Tag(models.Model):
    tag = models.CharField(max_length=200)
    id = models.AutoField(primary_key=True)

    def __str__(self):
        return self.tag