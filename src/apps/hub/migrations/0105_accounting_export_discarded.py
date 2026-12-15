# D-511: arquivo do Domínio gerado e descartado antes da importação.

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("hub", "0104_journal_entry_already_in_dominio"),
    ]

    operations = [
        migrations.AlterField(
            model_name="accountingexport",
            name="state",
            field=models.CharField(
                choices=[
                    ("generating", "Gerando"),
                    ("ready", "Arquivo gerado"),
                    ("confirmed", "Importação confirmada"),
                    ("failed", "Falhou"),
                    ("discarded", "Descartado"),
                ],
                default="generating",
                max_length=16,
            ),
        ),
    ]
