import datetime

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('mapapp', '0006_event_date'),
    ]

    operations = [
        migrations.AlterField(
            model_name='event',
            name='date',
            field=models.DateField(default=datetime.date.today),
        ),
    ]
