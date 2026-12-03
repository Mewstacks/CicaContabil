#requires -Version 5.1
<#
D-438/PC-33: how the accounting office posts one company's entries, learned from 13 months of its own ledger.
Reads CTLANCTO of the authorised company only and aggregates on this server: per debit/credit account pair and
history template (upper case, digits as #, up to 3 words) and per lot shape. Single entries, individual
amounts, document numbers and full history texts never leave the server. Also lists the company chart names
of the accounts that appear and small domain lookup tables about payment/write-off types (no company column).
Never writes to the ERP, never reads the agent configuration, never uploads. The company code is typed by the
operator and checked by SHA-256, so the public script does not carry it.

D-441: over SSH, where nothing can be typed, -CodigoEmpresa takes the code (same SHA-256 check) and
-ModuloCredencial points to CicaDominio.psm1, which opens the read-only connection with the credential the owner
saved under machine DPAPI. Without these parameters the script asks on screen, as before.
#>
[CmdletBinding()]
param(
    [string] $CodigoEmpresa,
    [string] $ModuloCredencial
)
$ErrorActionPreference = 'Stop'
if (-not [Environment]::Is64BitProcess) { throw 'Use o Windows PowerShell de 64 bits.' }
Add-Type -AssemblyName System.Data

$expectedCompanyCodeSha256 = 'fa2b7af0a811b9acde602aacb78e3638e8506dfead5fe6c3425b10b526f94bdd'
# D-446: empresas com extrato importado no Domínio em 2026 (só o SHA-256 do código, como acima).
$additionalCompanyCodeSha256 = @('71a1c003a2b855d85582c8f6c7648c49d3fe836408a7e1b5d9b222448acb3c1b','7cb676d57114874e00c536916e6dcad2a5d3cb8c9a5abc06335df359cd9a6ef9','0791963ca2667a23cf3268ad25d7bb6ca0ed287b192869703cdbcf0e87934c33','da70dfa4d9f95ac979f921e8e623358236313f334afcd06cddf8a5621cf6a1e9','612111a352a571cbed3927ec6f74948849bcc9fe8489bf4f0d6235afdc0a4ad7','0a1f1256f9bac68e806442aa76455bb761af5414855efa23c1b3fd54477c0ba1','0ef962215cc055786d516355238a80dacc204ecf9b160d0a252190bf5c0cc370','caa1aedb2a6ce96b39b9fde1a49e1ebcb431b6da4586da0aef56df9b78221d60','200dd69b70a88134b3a939de5f0b10c44a1675344329b9d9a5ad6b7342f978b2','9869a8a3a11a33284dc2bcc3d2e6ffd52cad30e2009c11dfe604e74dc21a887e','39e5b4830d4d9c14db7368a95b65d5463ea3d09520373723430c03a5a453b5df')
$windowStart = [DateTime]::new(2025, 10, 1)
$windowEnd = [DateTime]::new(2026, 11, 1)
$rowLimit = 200000
$pairLimit = 3000
$lotShapeLimit = 1500
$accountsPerSide = 6
$templateWords = 3
$lookupRowLimit = 30
$lookupTableLimit = 40
$commandTimeoutSeconds = 120
$totalMinutesLimit = 30
$identifierPattern = '^[A-Za-z_][A-Za-z0-9_]{0,127}$'
$lookupPattern = '(?i)TIPO_?BAIXA|BAIXA_?TIPO|TIPOS?_?PAG|FORMAS?_?PAG|TIPO_?PAGTO|TIPO_?RECEB|MOTIVO_?BAIXA'

$connection = $null
$builder = $null
$credential = $null
$credentialSource = 'typed'
$stage = 'company_prompt'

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

function New-Command([string]$Sql, [object[]]$Values) {
    $command = $connection.CreateCommand()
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
    return $command
}

function Get-Template([object]$Code, [object]$Text) {
    # Template only: digits become #, at most a few words, so names of people and document numbers mostly vanish.
    $clean = ''
    if ($null -ne $Text) { $clean = ([string]$Text).ToUpperInvariant() }
    $clean = [regex]::Replace($clean, '[0-9]+', '#')
    $clean = [regex]::Replace($clean, '[^A-Z#ÁÉÍÓÚÂÊÔÃÕÇÀÜ./ -]', ' ')
    $words = @($clean -split '\s+' | Where-Object { $_ -ne '' } | Select-Object -First $templateWords)
    $prefix = 'H0'
    if ($null -ne $Code) { $prefix = 'H' + [string][long]$Code }
    return ($prefix + '|' + ($words -join ' '))
}

function Get-SortedMonths([hashtable]$Months) {
    $sorted = [ordered]@{}
    foreach ($key in @($Months.Keys | Sort-Object)) { $sorted[$key] = $Months[$key] }
    return $sorted
}

function Add-Month([hashtable]$Entry, [string]$Month) {
    if (-not $Entry.months.ContainsKey($Month)) { $Entry.months[$Month] = 0 }
    $Entry.months[$Month]++
}

try {
    # Scope first: refuse any other company before asking for the database credential.
    if ($PSBoundParameters.ContainsKey('CodigoEmpresa')) {
        $typed = [string]$CodigoEmpresa
    } else {
        $typed = [string](Read-Host 'Código da empresa no Domínio (informado pela CICA)')
    }
    $typed = $typed.Trim()
    if ($typed -notmatch '^[0-9]{1,9}$') { throw 'Código de empresa inválido.' }
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { $typedSha = -join ($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($typed)) | ForEach-Object { $_.ToString('x2') }) } finally { $hasher.Dispose() }
    if ($typedSha -cne $expectedCompanyCodeSha256 -and $additionalCompanyCodeSha256 -notcontains $typedSha) { throw 'Empresa fora do escopo autorizado (D-438/D-446).' }
    $companyCode = [int]$typed

    if ($ModuloCredencial) {
        # D-441: credential saved once by the owner (machine DPAPI). Not the agent configuration.
        $stage = 'saved_credential'
        Import-Module -Name $ModuloCredencial -Force
        $connection = New-CicaDominioConnection -NaoAbrir
        $credentialSource = 'saved_dpapi_d441'
    } else {
        $stage = 'credential_prompt'
        # Local entry only. Never inspect the registry or decrypt the agent configuration.
        $credential = Get-Credential -UserName 'EXTERNO' -Message 'Somente leitura: informe a credencial local do Domínio. Não a envie ao chat.'
        if ($null -eq $credential) { throw 'Consulta cancelada.' }
        $builder = New-Object System.Data.Odbc.OdbcConnectionStringBuilder
        $builder['DSN'] = 'CICA_CONTAD'
        $builder['UID'] = $credential.UserName
        $builder['PWD'] = $credential.GetNetworkCredential().Password
        $connection = New-Object System.Data.Odbc.OdbcConnection -ArgumentList $builder.ConnectionString
    }
    $connection.ConnectionTimeout = 20
    $stage = 'opening_connection'
    $connection.Open()
    if ($null -ne $builder) { $builder.Clear() }
    $credential = $null
    $timer = [Diagnostics.Stopwatch]::StartNew()

    $completed = $true
    $interruptedReason = $null
    $pairs = @{}
    $lots = @{}
    $chartCompanies = @{}
    $rowsRead = 0

    $stage = 'reading_entries'
    $command = New-Command 'SELECT TOP 200001 l.codi_lote, l.data_lan, l.cdeb_lan, l.ccre_lan, l.vlor_lan, l.chis_lan, l.codi_his, l.CODI_EMP_PLANO FROM bethadba.CTLANCTO l WHERE l.codi_emp = ? AND l.data_lan >= ? AND l.data_lan < ? ORDER BY l.codi_lote, l.nume_lan' @($companyCode, $windowStart, $windowEnd)
    $reader = $null
    try {
        $reader = $command.ExecuteReader()
        while ($reader.Read()) {
            $rowsRead++
            if ($rowsRead -gt $rowLimit) { $completed = $false; $interruptedReason = 'linhas_acima_do_limite'; break }
            if (($rowsRead % 5000) -eq 1 -and $timer.Elapsed.TotalMinutes -gt $totalMinutesLimit) { $completed = $false; $interruptedReason = 'tempo_total_excedido'; break }
            $lot = [long]$reader.GetValue(0)
            $month = ([DateTime]$reader.GetValue(1)).ToString('yyyy-MM')
            $debit = 0; if (-not $reader.IsDBNull(2)) { $debit = [long]$reader.GetValue(2) }
            $credit = 0; if (-not $reader.IsDBNull(3)) { $credit = [long]$reader.GetValue(3) }
            $cents = 0; if (-not $reader.IsDBNull(4)) { $cents = [long][Math]::Round([decimal]$reader.GetValue(4) * 100) }
            $text = $null; if (-not $reader.IsDBNull(5)) { $text = $reader.GetValue(5) }
            $code = $null; if (-not $reader.IsDBNull(6)) { $code = $reader.GetValue(6) }
            if (-not $reader.IsDBNull(7)) { $chartCompanies[[long]$reader.GetValue(7)] = $true }
            $template = Get-Template $code $text

            $key = '{0}|{1}|{2}' -f $debit, $credit, $template
            if (-not $pairs.ContainsKey($key)) { $pairs[$key] = @{ debit = $debit; credit = $credit; template = $template; n = 0; cents = [long]0; months = @{}; lots = New-Object 'System.Collections.Generic.HashSet[long]' } }
            $pair = $pairs[$key]
            $pair.n++
            $pair.cents += $cents
            Add-Month $pair $month
            [void]$pair.lots.Add($lot)

            if (-not $lots.ContainsKey($lot)) { $lots[$lot] = @{ month = $month; template = $template; debits = New-Object 'System.Collections.Generic.SortedSet[long]'; credits = New-Object 'System.Collections.Generic.SortedSet[long]'; lines = 0; cents = [long]0 } }
            $entry = $lots[$lot]
            $entry.lines++
            if ($debit -ne 0) { [void]$entry.debits.Add($debit); $entry.cents += $cents }
            if ($credit -ne 0) { [void]$entry.credits.Add($credit) }
        }
    } finally {
        if ($null -ne $reader) { $reader.Dispose() }
        $command.Dispose()
    }

    $stage = 'shaping_lots'
    $shapes = @{}
    foreach ($entry in $lots.Values) {
        $debits = @($entry.debits | Select-Object -First $accountsPerSide)
        $credits = @($entry.credits | Select-Object -First $accountsPerSide)
        $shapeKey = 'D:{0}|C:{1}|{2}' -f ($debits -join ','), ($credits -join ','), $entry.template
        if (-not $shapes.ContainsKey($shapeKey)) { $shapes[$shapeKey] = @{ debits = $debits; credits = $credits; more_accounts = $false; template = $entry.template; lots = 0; lines = 0; cents = [long]0; months = @{} } }
        $shape = $shapes[$shapeKey]
        if ($entry.debits.Count -gt $accountsPerSide -or $entry.credits.Count -gt $accountsPerSide) { $shape.more_accounts = $true }
        $shape.lots++
        $shape.lines += $entry.lines
        $shape.cents += $entry.cents
        Add-Month $shape $entry.month
    }

    $pairList = @($pairs.Values | Sort-Object -Property @{ Expression = { $_.n }; Descending = $true }, @{ Expression = { $_.template } } | Select-Object -First $pairLimit | ForEach-Object {
        [ordered]@{ debit = $_.debit; credit = $_.credit; template = $_.template; entries = $_.n; lots = $_.lots.Count; total_cents = $_.cents; months = (Get-SortedMonths $_.months) }
    })
    $shapeList = @($shapes.Values | Sort-Object -Property @{ Expression = { $_.lots }; Descending = $true }, @{ Expression = { $_.template } } | Select-Object -First $lotShapeLimit | ForEach-Object {
        [ordered]@{ debits = $_.debits; credits = $_.credits; more_accounts = $_.more_accounts; template = $_.template; lots = $_.lots; lines = $_.lines; debit_total_cents = $_.cents; months = (Get-SortedMonths $_.months) }
    })

    $stage = 'reading_chart'
    $used = @{}
    foreach ($item in $pairList) { if ($item.debit -ne 0) { $used[[long]$item.debit] = $true }; if ($item.credit -ne 0) { $used[[long]$item.credit] = $true } }
    foreach ($item in $shapeList) { foreach ($a in @($item.debits) + @($item.credits)) { $used[[long]$a] = $true } }
    $accounts = [ordered]@{}
    foreach ($chartCompany in @($chartCompanies.Keys | Sort-Object)) {
        $command = New-Command 'SELECT TOP 50001 a.codi_cta, a.nome_cta, a.clas_cta FROM bethadba.CTCONTAS a WHERE a.codi_emp = ?' @([int]$chartCompany)
        $reader = $null
        try {
            $reader = $command.ExecuteReader()
            while ($reader.Read()) {
                $account = [long]$reader.GetValue(0)
                if (-not $used.ContainsKey($account)) { continue }
                $name = ''; if (-not $reader.IsDBNull(1)) { $name = ([string]$reader.GetValue(1)).Trim() }
                $class = ''; if (-not $reader.IsDBNull(2)) { $class = ([string]$reader.GetValue(2)).Trim() }
                $accounts[[string]$account] = [ordered]@{ chart_company = [long]$chartCompany; name = $name; classification = $class }
            }
        } finally {
            if ($null -ne $reader) { $reader.Dispose() }
            $command.Dispose()
        }
    }

    $stage = 'reading_lookups'
    $lookups = New-Object 'System.Collections.Generic.List[object]'
    $tables = $connection.GetSchema('Tables', [string[]]@($null, 'bethadba', $null))
    $candidates = @($tables.Rows | Where-Object { ([string]$_.TABLE_SCHEM -ieq 'bethadba') -and ([string]$_.TABLE_NAME -match $identifierPattern) -and ([string]$_.TABLE_NAME -match $lookupPattern) } | ForEach-Object { [string]$_.TABLE_NAME } | Sort-Object -Unique | Select-Object -First $lookupTableLimit)
    foreach ($table in $candidates) {
        $lookup = [ordered]@{ name = $table; status = 'ok'; columns = @(); rows = @(); sql_states = @() }
        try {
            $columns = @($connection.GetSchema('Columns', [string[]]@($null, 'bethadba', $table, $null)).Rows | Where-Object { [string]$_.TABLE_NAME -ieq $table } | Sort-Object { [int]$_.ORDINAL_POSITION } | ForEach-Object { [string]$_.COLUMN_NAME })
            $lookup.columns = $columns
            if (@($columns | Where-Object { $_ -ieq 'CODI_EMP' }).Count -gt 0) { $lookup.status = 'tem_codigo_empresa'; $lookups.Add($lookup); continue }
            if (@($columns | Where-Object { $_ -notmatch $identifierPattern }).Count -gt 0 -or $columns.Count -eq 0 -or $columns.Count -gt 12) { $lookup.status = 'colunas_fora_do_padrao'; $lookups.Add($lookup); continue }
            $command = New-Command ('SELECT TOP {0} {1} FROM bethadba.{2}' -f ($lookupRowLimit + 1), ($columns -join ', '), $table) @()
            $reader = $null
            try {
                $reader = $command.ExecuteReader()
                $rows = New-Object 'System.Collections.Generic.List[object]'
                while ($reader.Read()) {
                    if ($rows.Count -ge $lookupRowLimit) { $lookup.status = 'mais_de_30_linhas'; $rows.Clear(); break }
                    $cells = New-Object object[] $reader.FieldCount
                    for ($c = 0; $c -lt $reader.FieldCount; $c++) {
                        if ($reader.IsDBNull($c)) { $cells[$c] = $null } else { $value = [string]$reader.GetValue($c); if ($value.Length -gt 80) { $value = $value.Substring(0, 80) }; $cells[$c] = $value.Trim() }
                    }
                    $rows.Add($cells)
                }
                $lookup.rows = @($rows.ToArray())
            } finally {
                if ($null -ne $reader) { $reader.Dispose() }
                $command.Dispose()
            }
        } catch {
            # Never keep exception Message/ToString: driver text may carry credentials or data.
            $lookup.status = 'erro'
            $lookup.sql_states = @(Get-SqlStates $_)
            if ([string]$connection.State -ne 'Open') { $lookups.Add($lookup); $completed = $false; $interruptedReason = 'conexao_perdida'; break }
        }
        $lookups.Add($lookup)
    }
    $connection.Close()

    $result = [ordered]@{
        version = 'contad-ledger-patterns-v1'
        completed = $completed
        interrupted_reason = $interruptedReason
        observed_at_utc = [DateTime]::UtcNow.ToString('o')
        window_start = '2025-10-01'
        window_end_exclusive = '2026-11-01'
        company_code_sha256 = $expectedCompanyCodeSha256
        script_sha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
        rows_read = $rowsRead
        lots_read = $lots.Count
        pair_count = $pairs.Count
        pairs_reported = $pairList.Count
        lot_shape_count = $shapes.Count
        lot_shapes_reported = $shapeList.Count
        chart_companies = @($chartCompanies.Keys | Sort-Object)
        pairs = $pairList
        lot_shapes = $shapeList
        accounts = $accounts
        lookups = @($lookups.ToArray())
        single_entries_exported = $false
        individual_amounts_exported = $false
        documents_exported = $false
        full_history_exported = $false
        erp_write_performed = $false
        agent_configuration_read = $false
        credential_source = $credentialSource
        network_upload_performed = $false
        elapsed_seconds = [Math]::Round($timer.Elapsed.TotalSeconds, 2)
    }

    $stage = 'writing_private_report'
    $outputDirectory = Join-Path ([Environment]::GetFolderPath('UserProfile')) ('Downloads\CICA-CONTAD-Padroes-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($outputDirectory)
    $acl = New-Object Security.AccessControl.DirectorySecurity
    $acl.SetAccessRuleProtection($true, $false)
    $userSid = [Security.Principal.WindowsIdentity]::GetCurrent().User
    foreach ($sid in @($userSid, (New-Object Security.Principal.SecurityIdentifier('S-1-5-18')), (New-Object Security.Principal.SecurityIdentifier('S-1-5-32-544')))) {
        $rule = New-Object Security.AccessControl.FileSystemAccessRule($sid, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
        $acl.AddAccessRule($rule)
    }
    Set-Acl -LiteralPath $outputDirectory -AclObject $acl
    $outputPath = Join-Path $outputDirectory 'padroes.json'
    $json = $result | ConvertTo-Json -Depth 8 -Compress
    [IO.File]::WriteAllText($outputPath, $json, (New-Object Text.UTF8Encoding($false)))

    Write-Host ('Lançamentos lidos: {0} em {1} lotes; {2} pares de contas ({3} no relatório); {4} formatos de lote ({5} no relatório).' -f $rowsRead, $lots.Count, $pairs.Count, $pairList.Count, $shapes.Count, $shapeList.Count)
    Write-Host ('Tabelas de tipos de baixa/pagamento: {0}.' -f $lookups.Count)
    if (-not $completed) { Write-Host ('ATENÇÃO: leitura interrompida (' + $interruptedReason + '); o relatório está incompleto.') }
    Write-Host ('Arquivo local restrito: ' + $outputPath)
    Write-Host ('SHA-256: ' + (Get-FileHash -Algorithm SHA256 -LiteralPath $outputPath).Hash.ToLowerInvariant())
    Write-Host 'Só agregados: nenhum lançamento individual, documento ou histórico inteiro saiu do servidor; nada foi enviado.'
    if (-not $completed) { exit 2 }
} catch {
    # Never emit exception Message/ToString: driver text may include credentials.
    $types = New-Object 'System.Collections.Generic.List[string]'
    $exception = $_.Exception
    for ($depth = 0; $null -ne $exception -and $depth -lt 8; $depth++) { $types.Add($exception.GetType().Name); $exception = $exception.InnerException }
    [ordered]@{
        version = 'contad-ledger-patterns-v1'
        completed = $false
        stage = $stage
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
