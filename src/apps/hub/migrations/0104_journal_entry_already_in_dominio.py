# D-509: lançamento levado por “Levar também os já no Domínio”.

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("hub", "0103_financial_account_ofx_reference"),
    ]

    operations = [
        migrations.AddField(
            model_name="journalentry",
            name="already_in_dominio",
            field=models.BooleanField(db_default=False, default=False),
        ),
    ]
