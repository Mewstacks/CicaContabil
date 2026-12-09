from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("intelligence", "0042_dominio_source_collection")]

    operations = [
        migrations.AlterField(
            model_name="dominiosourcecollection",
            name="kind",
            field=models.CharField(
                choices=[
                    ("statement", "Extrato importado no Domínio"),
                    ("title_position", "Posição de títulos"),
                    ("settlements", "Baixas de títulos do mês"),
                ],
                max_length=16,
            ),
        ),
    ]
