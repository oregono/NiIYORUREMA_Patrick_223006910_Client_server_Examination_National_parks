
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0003_activity_booking_nationalpark_visitslot_and_more'),
    ]

    operations = [

        # Remove old Django User relationships
        migrations.RemoveField(
            model_name='booking',
            name='user',
        ),

        migrations.RemoveField(
            model_name='visitorprofile',
            name='user',
        ),

        # Connect bookings to visitor profiles
        migrations.AddField(
            model_name='booking',
            name='visitor',
            field=models.ForeignKey(
                default=None,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='bookings',
                to='members.visitorprofile',
            ),
            preserve_default=False,
        ),

        # Add daily visitor capacity to national parks
        migrations.AddField(
            model_name='nationalpark',
            name='daily_limit',
            field=models.PositiveIntegerField(
                default=None,
                validators=[django.core.validators.MinValueValidator(1)],
            ),
            preserve_default=False,
        ),

        # Add park relationship to permits
        migrations.AddField(
            model_name='permit',
            name='park',
            field=models.ForeignKey(
                default=None,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='permits',
                to='members.nationalpark',
            ),
            preserve_default=False,
        ),

        # Add visit date to permits
        migrations.AddField(
            model_name='permit',
            name='visit_date',
            field=models.DateField(default=None),
            preserve_default=False,
        ),

        # Add visitor relationship to permits
        migrations.AddField(
            model_name='permit',
            name='visitor',
            field=models.ForeignKey(
                default=None,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='permits',
                to='members.visitorprofile',
            ),
            preserve_default=False,
        ),

        # Add number of visitors to permits
        migrations.AddField(
            model_name='permit',
            name='visitors',
            field=models.PositiveIntegerField(
                default=None,
                validators=[django.core.validators.MinValueValidator(1)],
            ),
            preserve_default=False,
        ),

        # Add Supabase visitor profile fields
        migrations.AddField(
            model_name='visitorprofile',
            name='created_at',
            field=models.DateTimeField(
                auto_now_add=True,
                default=None,
            ),
            preserve_default=False,
        ),

        migrations.AddField(
            model_name='visitorprofile',
            name='email',
            field=models.EmailField(
                default=None,
                max_length=254,
                unique=True,
            ),
            preserve_default=False,
        ),

        migrations.AddField(
            model_name='visitorprofile',
            name='full_name',
            field=models.CharField(
                default=None,
                max_length=200,
            ),
            preserve_default=False,
        ),

        migrations.AddField(
            model_name='visitorprofile',
            name='role',
            field=models.CharField(
                choices=[
                    ('VISITOR', 'Visitor'),
                    ('RANGER', 'Ranger'),
                ],
                default='VISITOR',
                max_length=20,
            ),
        ),

        migrations.AddField(
            model_name='visitorprofile',
            name='supabase_uid',
            field=models.UUIDField(
                default=None,
                unique=True,
            ),
            preserve_default=False,
        ),
    ]
