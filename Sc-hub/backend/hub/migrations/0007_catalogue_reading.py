from django.db import migrations, models
import django.db.models.deletion


def credit_existing(apps, schema_editor):
    Source = apps.get_model("hub", "Source")
    Source.objects.using(schema_editor.connection.alias).filter(
        site__url="https://www.wto.org/", attribution=""
    ).update(attribution="nouvelles de l’OMC")


class Migration(migrations.Migration):
    dependencies = [("hub", "0006_research"), ("auth", "0001_initial")]
    operations = [
        migrations.AlterField(model_name="source", name="key",
                              field=models.CharField(max_length=12, unique=True)),
        migrations.AddField(model_name="source", name="attribution",
                            field=models.CharField(blank=True, default="", max_length=160)),
        migrations.RunPython(credit_existing, migrations.RunPython.noop),
        migrations.CreateModel(
            name="Reading",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("read", models.BooleanField(default=False)),
                ("favorite", models.BooleanField(default=False)),
                ("publication", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="hub.publication")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="auth.user")),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("user", "publication"), name="user_publication")]},
        ),
    ]
