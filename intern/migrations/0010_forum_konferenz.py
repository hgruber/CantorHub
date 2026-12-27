import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


def raeume_anlegen(apps, schema_editor):
    """Jedes vorhandene Forum bekommt seinen eigenen unratbaren Raum-Namen."""
    Forum = apps.get_model("intern", "Forum")
    verbindung = schema_editor.connection.alias
    for forum in Forum.objects.using(verbindung).filter(konferenz_raum__isnull=True):
        forum.konferenz_raum = uuid.uuid4()
        forum.save(using=verbindung, update_fields=["konferenz_raum"])


class Migration(migrations.Migration):

    dependencies = [
        ("intern", "0009_bestellung"),
    ]

    operations = [
        migrations.AddField(
            model_name="forum",
            name="konferenz_raum",
            field=models.UUIDField(blank=True, editable=False, null=True),
        ),
        migrations.RunPython(raeume_anlegen, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="forum",
            name="konferenz_raum",
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
        migrations.DeleteModel(
            name="AnrufTeilnehmer",
        ),
        migrations.DeleteModel(
            name="Anruf",
        ),
        migrations.CreateModel(
            name="ForumKonferenzTeilnehmer",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "beigetreten_am",
                    models.DateTimeField(default=django.utils.timezone.now),
                ),
                (
                    "zuletzt_gesehen",
                    models.DateTimeField(default=django.utils.timezone.now),
                ),
                (
                    "forum",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="konferenz_teilnehmer",
                        to="intern.forum",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="forum_konferenz_teilnahmen",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "verbose_name": "Konferenzteilnahme",
                "verbose_name_plural": "Konferenzteilnahmen",
                "ordering": ("id",),
                "indexes": [
                    models.Index(
                        fields=["forum", "zuletzt_gesehen"],
                        name="forum_konferenz_zuletzt_idx",
                    )
                ],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("forum", "user"),
                        name="uniq_forum_konferenz_teilnehmer",
                    )
                ],
            },
        ),
    ]
