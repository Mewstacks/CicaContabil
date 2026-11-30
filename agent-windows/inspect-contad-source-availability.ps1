#requires -Version 5.1
<#
D-431/PC-33: which month-closing sources of one company already exist in the Dominio database.
Metadata plus row COUNTS only (total, before the window and per month 09-11/2026). Never selects
values, names, descriptions, documents or balances; never writes to the ERP; never reads the agent
configuration; never uploads. The company code is typed by the operator and checked by SHA-256,
so the public script does not carry it.
#>
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
if (-not [Environment]::Is64BitProcess) { throw 'Use o Windows PowerShell de 64 bits.' }
Add-Type -AssemblyName System.Data

$expectedCompanyCodeSha256 = 'fa2b7af0a811b9acde602aacb78e3638e8506dfead5fe6c3425b10b526f94bdd'
$windowStart = [DateTime]::new(2026, 9, 1)
$windowEnd = [DateTime]::new(2026, 12, 1)
$windowMonths = @('2026-09', '2026-10', '2026-11')
$objectLimit = 2500
$dateColumnLimit = 4
$commandTimeoutSeconds = 120
$totalMinutesLimit = 30
$consecutiveErrorLimit = 300
# First match wins. Names only; a match is a candidate, never proof of meaning.
$families = [ordered]@{
    extrato_bancario = '^CT(EXTRATO|SALDOEXTRATO|CONCILIABANCO|CONCILIACAO_BANCARIA)|ICEBERG'
    cobranca_boletos = 'COBRAN|BOLET|FRANCES|CNAB|RETORNO_BANC|REMESSA'
    titulos_baixas = '^EF(ENTRADAS|SAIDAS|SERVICOS)(_)?(PAR|PAG)'
    guias_impostos = '^EF(PAGIMP|VIMPOSTOS|PARCELAMENTO|GNRE)|GUIA|DARF|GRF|DCTF'
    financeiro = 'APLICAC|INVESTIM|EMPRESTIM|FINANCIAM|CARTAO|CONSORC|LEASING|ONBALANCE|CONTA_FINANCEIRA'
    documentos = 'DOCUMENTO|ANEXO|ARQUIVO|DIGITALIZ|IMAGEM'
    caixa = '^CTCONTACAIXA|LIVRO_CAIXA'
    folha = '^FO'
}
$identifierPattern = '^[A-Za-z_][A-Za-z0-9_]{0,127}$'
$dateTypes = @('date', 'timestamp', 'datetime', 'timestamp with time zone', 'smalldatetime')
$preferredDateName = '(?i)DATA|DT_|COMPET|VENC|PAG|EMIS|PERIODO|BAIXA|LANC|EXTRATO'

$connection = $null
$builder = $null
$credential = $null
$stage = 'company_prompt'
$objectIndex = 0

function Get-SqlStates([object]$ErrorRecord) {
    $states = New-Object 'System.Collections.Generic.List[string]'
    $exception = $ErrorRecord.Exception
    for ($depth = 0; $null -ne $exception -and $depth -lt 8; $depth++) {
        if ($exception -is [System.Data.Odbc.OdbcException]) {
            foreach ($item in @($exception.Errors | Select-Object -First 20)) {
                if ($item.SQLState -match '^[A-Z0-9]{5}$') { $states.Add([string]$item.SQLState) }
            }
        }
        $exception = $exception.InnerException
    }
    return @($states.ToArray() | Select-Object -Unique)
}

function Invoke-Rows([string]$Sql, [object[]]$Values) {
    $command = $connection.CreateCommand()
    $reader = $null
    try {
        $command.CommandTimeout = $commandTimeoutSeconds
        $command.CommandText = $Sql
        for ($i = 0; $i -lt $Values.Count; $i++) {
            $value = $Values[$i]
            if ($value -is [DateTime]) {
                $parameter = $command.Parameters.Add("@p$i", [System.Data.Odbc.OdbcType]::Date)
            } else {
                $parameter = $command.Parameters.Add("@p$i", [System.Data.Odbc.OdbcType]::Int)
            }
            $parameter.Value = $value
        }
        $reader = $command.ExecuteReader()
        $rows = New-Object 'System.Collections.Generic.List[object]'
        while ($reader.Read()) {
            if ($rows.Count -ge 64) { throw 'Agregado com mais linhas que o esperado.' }
            $cells = New-Object object[] $reader.FieldCount
            for ($c = 0; $c -lt $reader.FieldCount; $c++) {
                if ($reader.IsDBNull($c)) { $cells[$c] = $null } else { $cells[$c] = [long]$reader.GetValue($c) }
            }
            $rows.Add($cells)
        }
        return , $rows.ToArray()
    } finally {
        if ($null -ne $reader) { $reader.Dispose() }
        $command.Dispose()
    }
}

try {
    # Scope first: refuse any other company before asking for the database credential.
    $typed = [string](Read-Host 'Código da empresa no Domínio (informado pela CICA)')
    $typed = $typed.Trim()
    if ($typed -notmatch '^[0-9]{1,9}$') { throw 'Código de empresa inválido.' }
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { $typedSha = -join ($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($typed)) | ForEach-Object { $_.ToString('x2') }) } finally { $hasher.Dispose() }
    if ($typedSha -cne $expectedCompanyCodeSha256) { throw 'Empresa fora do escopo autorizado (D-431).' }
    $companyCode = [int]$typed

    $stage = 'credential_prompt'
    # Local entry only. Never inspect the registry or decrypt the agent configuration.
    $credential = Get-Credential -UserName 'EXTERNO' -Message 'Somente leitura: informe a credencial local do Domínio. Não a envie ao chat.'
    if ($null -eq $credential) { throw 'Consulta cancelada.' }
    $builder = New-Object System.Data.Odbc.OdbcConnectionStringBuilder
    $builder['DSN'] = 'CICA_CONTAD'
    $builder['UID'] = $credential.UserName
    $builder['PWD'] = $credential.GetNetworkCredential().Password
    $connection = New-Object System.Data.Odbc.OdbcConnection -ArgumentList $builder.ConnectionString
    $connection.ConnectionTimeout = 20
    $stage = 'opening_connection'
    $connection.Open()
    $builder.Clear()
    $credential = $null
    $timer = [Diagnostics.Stopwatch]::StartNew()

    $stage = 'reading_tables'
    # System.Data.Odbc Tables/Views accept three restrictions; Columns accepts four.
    $tables = $connection.GetSchema('Tables', [string[]]@($null, 'bethadba', $null))
    $stage = 'reading_views'
    $views = $connection.GetSchema('Views', [string[]]@($null, 'bethadba', $null))
    $stage = 'selecting_objects'
    $seen = @{}
    $candidates = New-Object 'System.Collections.Generic.List[object]'
    foreach ($row in (@($tables.Rows) + @($views.Rows))) {
        if ([string]$row.TABLE_SCHEM -ine 'bethadba') { continue }
        $name = [string]$row.TABLE_NAME
        if ($name -notmatch $identifierPattern) { continue }
        $upper = $name.ToUpperInvariant()
        if ($seen.ContainsKey($upper)) { continue }
        foreach ($family in $families.Keys) {
            if ($upper -match $families[$family]) {
                $seen[$upper] = $true
                $candidates.Add([ordered]@{ name = $name; kind = [string]$row.TABLE_TYPE; family = $family })
                break
            }
        }
    }
    if ($candidates.Count -gt $objectLimit) { throw 'Mais objetos que o limite; nenhum resultado parcial será apresentado como completo.' }
    $candidates = @($candidates | Sort-Object { $_.family }, { $_.name })

    $objects = New-Object 'System.Collections.Generic.List[object]'
    $completed = $true
    $interruptedReason = $null
    $consecutiveErrors = 0
    foreach ($candidate in $candidates) {
        $objectIndex++
        if ($timer.Elapsed.TotalMinutes -gt $totalMinutesLimit) { $completed = $false; $interruptedReason = 'tempo_total_excedido'; break }
        if ($consecutiveErrors -ge $consecutiveErrorLimit) { $completed = $false; $interruptedReason = 'erros_consecutivos'; break }
        $entry = [ordered]@{
            name = $candidate.name; kind = $candidate.kind; family = $candidate.family
            company_column = $false; company_rows = $null; date_columns = @(); status = 'ok'; sql_states = @()
        }
        try {
            $stage = 'reading_columns'
            $columns = $connection.GetSchema('Columns', [string[]]@($null, 'bethadba', $candidate.name, $null))
            $own = @($columns.Rows | Where-Object {
                ([string]$_.TABLE_SCHEM -ieq 'bethadba') -and ([string]$_.TABLE_NAME -ieq $candidate.name)
            } | Sort-Object { [int]$_.ORDINAL_POSITION })
            $companyColumn = @($own | Where-Object { [string]$_.COLUMN_NAME -ieq 'CODI_EMP' } | Select-Object -First 1)
            if ($companyColumn.Count -eq 0) {
                # Counting a table without the company key would count other companies.
                $entry.status = 'sem_codigo_empresa'
                $objects.Add($entry)
                $consecutiveErrors = 0
                continue
            }
            $entry.company_column = $true
            $companyName = [string]$companyColumn[0].COLUMN_NAME
            if ($companyName -notmatch $identifierPattern) { throw 'Identificador inesperado.' }
            $stage = 'counting_company_rows'
            $total = Invoke-Rows ("SELECT COUNT(*) FROM bethadba.{0} WHERE {1} = ?" -f $candidate.name, $companyName) @($companyCode)
            $entry.company_rows = [long]$total[0][0]
            if ($entry.company_rows -gt 0) {
                $dates = @($own | Where-Object {
                    ($dateTypes -contains ([string]$_.TYPE_NAME).ToLowerInvariant()) -and ([string]$_.COLUMN_NAME -match $identifierPattern)
                } | Sort-Object { if ([string]$_.COLUMN_NAME -match $preferredDateName) { 0 } else { 1 } }, { [int]$_.ORDINAL_POSITION } | Select-Object -First $dateColumnLimit)
                $dateEntries = New-Object 'System.Collections.Generic.List[object]'
                foreach ($dateColumn in $dates) {
                    $column = [string]$dateColumn.COLUMN_NAME
                    $stage = 'counting_months'
                    $months = [ordered]@{}
                    foreach ($month in $windowMonths) { $months[$month] = [long]0 }
                    $grouped = Invoke-Rows ("SELECT YEAR({2}), MONTH({2}), COUNT(*) FROM bethadba.{0} WHERE {1} = ? AND {2} >= ? AND {2} < ? GROUP BY YEAR({2}), MONTH({2})" -f $candidate.name, $companyName, $column) @($companyCode, $windowStart, $windowEnd)
                    foreach ($cells in $grouped) {
                        $key = '{0:D4}-{1:D2}' -f [int]$cells[0], [int]$cells[1]
                        if (-not $months.Contains($key)) { throw 'Mês fora da janela.' }
                        $months[$key] = [long]$cells[2]
                    }
                    $before = Invoke-Rows ("SELECT COUNT(*) FROM bethadba.{0} WHERE {1} = ? AND {2} < ?" -f $candidate.name, $companyName, $column) @($companyCode, $windowStart)
                    $dateEntries.Add([ordered]@{ column = $column; type = [string]$dateColumn.TYPE_NAME; before_window = [long]$before[0][0]; months = $months })
                }
                $entry.date_columns = @($dateEntries.ToArray())
            }
            $consecutiveErrors = 0
        } catch {
            # Never keep exception Message/ToString: driver text may carry credentials or data.
            $entry.status = 'erro'
            $entry.sql_states = @(Get-SqlStates $_)
            $consecutiveErrors++
            # A refused table (permission, timeout) is recorded and skipped; a lost connection stops the run.
            if ([string]$connection.State -ne 'Open') {
                $objects.Add($entry)
                $completed = $false
                $interruptedReason = 'conexao_perdida'
                break
            }
        }
        $objects.Add($entry)
    }
    $connection.Close()

    $stage = 'summarising'
    $summary = New-Object 'System.Collections.Generic.List[object]'
    foreach ($family in $families.Keys) {
        $members = @($objects | Where-Object { $_.family -eq $family })
        $withRows = @($members | Where-Object { $_.company_rows -gt 0 })
        $inWindow = @($withRows | Where-Object {
            @($_.date_columns | Where-Object { (@($_.months.Values) | Measure-Object -Sum).Sum -gt 0 }).Count -gt 0
        })
        $summary.Add([ordered]@{
            family = $family
            objects = $members.Count
            with_company_column = @($members | Where-Object { $_.company_column }).Count
            with_company_rows = $withRows.Count
            with_rows_in_window = $inWindow.Count
            errors = @($members | Where-Object { $_.status -eq 'erro' }).Count
            tables_in_window = @($inWindow | Select-Object -First 40 | ForEach-Object { $_.name })
        })
    }
    $result = [ordered]@{
        version = 'contad-source-availability-v1'
        completed = $completed
        interrupted_reason = $interruptedReason
        observed_at_utc = [DateTime]::UtcNow.ToString('o')
        window_start = '2026-09-01'
        window_end_exclusive = '2026-12-01'
        company_code_sha256 = $expectedCompanyCodeSha256
        script_sha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
        families = @($summary.ToArray())
        objects = @($objects.ToArray())
        object_count = $objects.Count
        values_selected = $false
        erp_write_performed = $false
        agent_configuration_read = $false
        network_upload_performed = $false
        semantics_verified = $false
        elapsed_seconds = [Math]::Round($timer.Elapsed.TotalSeconds, 2)
    }

    $stage = 'writing_private_report'
    $outputDirectory = Join-Path ([Environment]::GetFolderPath('UserProfile')) ('Downloads\CICA-CONTAD-Fontes-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($outputDirectory)
    $acl = New-Object Security.AccessControl.DirectorySecurity
    $acl.SetAccessRuleProtection($true, $false)
    $userSid = [Security.Principal.WindowsIdentity]::GetCurrent().User
    foreach ($sid in @($userSid, (New-Object Security.Principal.SecurityIdentifier('S-1-5-18')), (New-Object Security.Principal.SecurityIdentifier('S-1-5-32-544')))) {
        $rule = New-Object Security.AccessControl.FileSystemAccessRule($sid, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
        $acl.AddAccessRule($rule)
    }
    Set-Acl -LiteralPath $outputDirectory -AclObject $acl
    $outputPath = Join-Path $outputDirectory 'fontes.json'
    $json = $result | ConvertTo-Json -Depth 10
    [IO.File]::WriteAllText($outputPath, $json, (New-Object Text.UTF8Encoding($false)))

    foreach ($line in $summary) {
        Write-Host ('{0}: {1} objetos, {2} com dados da empresa, {3} com dados em 09-11/2026, {4} com erro' -f $line.family, $line.objects, $line.with_company_rows, $line.with_rows_in_window, $line.errors)
        if ($line.tables_in_window.Count -gt 0) { Write-Host ('  ' + ($line.tables_in_window -join ', ')) }
    }
    if (-not $completed) { Write-Host ('ATENÇÃO: leitura interrompida (' + $interruptedReason + '); o relatório está incompleto.') }
    Write-Host ('Arquivo local restrito: ' + $outputPath)
    Write-Host ('SHA-256: ' + (Get-FileHash -Algorithm SHA256 -LiteralPath $outputPath).Hash.ToLowerInvariant())
    Write-Host 'Nenhum valor foi lido e nada foi enviado. Contagem não comprova o significado das tabelas.'
    if (-not $completed) { exit 2 }
} catch {
    # Never emit exception Message/ToString: driver text may include credentials.
    $types = New-Object 'System.Collections.Generic.List[string]'
    $exception = $_.Exception
    for ($depth = 0; $null -ne $exception -and $depth -lt 8; $depth++) { $types.Add($exception.GetType().Name); $exception = $exception.InnerException }
    [ordered]@{
        version = 'contad-source-availability-v1'
        completed = $false
        stage = $stage
        object_index = $objectIndex
        exception_types = @($types.ToArray())
        sql_states = @(Get-SqlStates $_)
    } | ConvertTo-Json -Depth 5 | Write-Host
    Write-Error ('Leitura não concluída. Tipo: ' + $_.Exception.GetType().Name + '. Envie só o JSON acima, sem credenciais.') -ErrorAction Continue
    exit 1
} finally {
    if ($null -ne $connection) { $connection.Dispose() }
    if ($null -ne $builder) { $builder.Clear() }
    $credential = $null
}
