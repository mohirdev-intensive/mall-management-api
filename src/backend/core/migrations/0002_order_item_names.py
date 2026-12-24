from django.db import migrations, models


class Migration(migrations.Migration):
    """OrderItem keeps the item name in all 4 languages (decisions 2026-12-22, option B).

    The old single "name" column (uz-lat) becomes "name_uz_lat"; the other 3 languages start empty.
    """

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='orderitem',
            old_name='name',
            new_name='name_uz_lat',
        ),
        migrations.AddField(
            model_name='orderitem',
            name='name_uz_cyr',
            field=models.CharField(blank=True, max_length=200, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='orderitem',
            name='name_ru',
            field=models.CharField(blank=True, max_length=200, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='orderitem',
            name='name_en',
            field=models.CharField(blank=True, max_length=200, default=''),
            preserve_default=False,
        ),
    ]
