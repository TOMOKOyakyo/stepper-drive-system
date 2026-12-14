# =====================================================================
#  serial-cmd.ps1  —— 不装任何软件，直接和 Arduino 串口对话
#
#  用法：
#    .\serial-cmd.ps1 -List                     列出可用串口
#    .\serial-cmd.ps1 -Port COM5 -Cmd "H"       发一条命令，等 2 秒看回复
#    .\serial-cmd.ps1 -Port COM5 -Cmd "POS B" -Wait 4
#    .\serial-cmd.ps1 -Port COM5 -Monitor 10    只听 10 秒（不发送）
#
#  说明：打开串口时不拉 DTR，所以板子不会复位；想看重启横幅按板上的 RESET。
# =====================================================================
param(
    [string]$Port = "",
    [int]$Baud = 115200,
    [string]$Cmd = "",
    [int]$Wait = 2,
    [int]$Monitor = 0,
    [switch]$List
)

if ($List -or [string]::IsNullOrWhiteSpace($Port)) {
    $ports = [System.IO.Ports.SerialPort]::GetPortNames()
    if ($ports.Count -eq 0) {
        Write-Host "没有发现任何串口。检查 USB 是否插好、CH340 驱动是否装了。" -ForegroundColor Yellow
    } else {
        Write-Host "可用串口：" -ForegroundColor Green
        $ports | ForEach-Object {
            $isBt = $false
            try {
                $d = (Get-CimInstance Win32_SerialPort -ErrorAction SilentlyContinue |
                      Where-Object { $_.DeviceID -eq $_ }) | Out-Null
            } catch { }
            Write-Host ("  {0}" -f $_)
        }
        Write-Host "提示：蓝牙虚拟串口也在里面（COM3/4/5/7/8/9 常见），插上 UNO 后一般会多出一个 COM 号。" -ForegroundColor DarkGray
    }
    exit 0
}

$sp = New-Object System.IO.Ports.SerialPort
$sp.PortName = $Port
$sp.BaudRate = $Baud
$sp.Parity = [System.IO.Ports.Parity]::None
$sp.DataBits = 8
$sp.StopBits = [System.IO.Ports.StopBits]::One
$sp.Handshake = [System.IO.Ports.Handshake]::None
$sp.DtrEnable = $false
$sp.RtsEnable = $false
$sp.NewLine = "`n"
$sp.ReadTimeout = 150

try {
    $sp.Open()
} catch {
    Write-Host ("打不开 {0}：{1}" -f $Port, $_.Exception.Message) -ForegroundColor Red
    Write-Host "常见原因：串口被别的软件占用（串口监视器、PuTTY、Arduino IDE 都开着）。" -ForegroundColor DarkGray
    exit 1
}

Write-Host ("已打开 {0} @ {1} 8N1" -f $Port, $Baud) -ForegroundColor Green

# 板子刚上电/复位时，串口里可能残留半行，先发一个空行冲掉，
# 否则第一条命令会被拼成乱码（实测会返回 ERR:UNKNOWN）
Start-Sleep -Milliseconds 1200
$sp.Write("`n")
Start-Sleep -Milliseconds 200
$sp.DiscardInBuffer()

if ($Cmd -ne "") {
    $sp.Write($Cmd + "`n")
    Write-Host ("> " + $Cmd) -ForegroundColor Cyan
}

$secs = if ($Monitor -gt 0) { $Monitor } else { $Wait }
$deadline = (Get-Date).AddSeconds($secs)
while ((Get-Date) -lt $deadline) {
    try {
        $line = $sp.ReadLine()
        Write-Host $line.TrimEnd()
    } catch {
        Start-Sleep -Milliseconds 20
    }
}

$sp.Close()
$sp.Dispose()
Write-Host "(已关闭串口)" -ForegroundColor DarkGray
