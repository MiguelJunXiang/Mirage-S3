"""Constants for command validation"""

# Allowed shell commands (expanded for better usability)
ALLOWED_COMMANDS = [
    # File operations
    'ls', 'cat', 'head', 'tail', 'wc', 'grep', 'find', 'sort', 'uniq',
    'touch', 'mkdir', 'rmdir', 'rm', 'mv', 'cp', 'ln', 'chmod', 'chown',
    'echo', 'printf', 'date', 'file', 'stat', 'du', 'df', 'basename',
    'dirname', 'realpath', 'readlink', 'tr', 'cut', 'paste', 'join',
    'comm', 'diff', 'patch', 'sed', 'awk', 'tee', 'xargs',
    
    # Compression
    'tar', 'gzip', 'gunzip', 'zip', 'unzip', 'bzip2', 'bunzip2',
    
    # Utilities
    'seq', 'time', 'cal', 'whoami', 'hostname', 'uname', 'uptime',
]

# Forbidden patterns (for safety) - more precise patterns
FORBIDDEN_PATTERNS = [
    # Dangerous rm patterns - specific and precise
    r'rm\s+-rf\s+/\s*$',           # rm -rf / 
    r'rm\s+-rf\s+/s3/\s*$',        # rm -rf /s3/ (whole bucket)
    r'rm\s+-rf\s+/s3/\s*&&',       # rm -rf /s3/ && something
    r'rm\s+-rf\s+/\s*&&',          # rm -rf / && something
    r'rm\s+-rf\s+/\s+\*',          # rm -rf /*
    r'rm\s+-rf\s+/s3/\s+\*',       # rm -rf /s3/*
    
    # System destructive commands
    r'mkfs\.',                      # mkfs.*
    r'mkfs\s',                      # mkfs with space
    r'dd\s+if=',                    # dd if= (can be destructive)
    r'dd\s+of=',                    # dd of= (can be destructive)
    r'fdisk\s',                     # fdisk
    r'parted\s',                    # parted
    
    # System management
    r'shutdown\s',                  # shutdown
    r'reboot\s',                    # reboot
    r'halt\s',                      # halt
    r'poweroff\s',                  # poweroff
    r'init\s+\d',                   # init with number
    r'systemctl\s+(stop|restart|disable|mask)',  # Dangerous systemctl
    
    # Privilege escalation
    r'sudo\s',                      # sudo
    r'su\s',                        # su
    r'chmod\s+777\s+/',             # chmod 777 /
    r'chmod\s+777\s+/s3/',          # chmod 777 /s3/
    r'chmod\s+-R\s+777',            # chmod -R 777 (recursive dangerous)
    r'chown\s+-R',                  # chown -R (recursive dangerous)
    r'chown\s+root',                # chown root
    r'chown\s+:root',               # chown :root
    
    # Package management
    r'apt-get\s+(install|remove|purge|autoremove)',  # Package changes
    r'yum\s+(install|remove|erase)',                 # Package changes
    r'pip\s+(install|uninstall)',                    # Python package changes
    r'npm\s+(install|uninstall)',                    # Node package changes
    r'gem\s+install',                               # Ruby gem install
    
    # System file modifications
    r'>\s*/etc/',                    # Writing to /etc/
    r'>>\s*/etc/',                   # Appending to /etc/
    r'>\s*/boot/',                   # Writing to /boot/
    r'>\s*/sys/',                    # Writing to /sys/
    r'>\s*/proc/',                   # Writing to /proc/
    
    # Network recon/attacks
    r'nc\s+-',                       # netcat with options
    r'nmap\s',                       # nmap
    r'masscan\s',                    # masscan
    r'hydra\s',                      # hydra
    r'john\s',                       # john the ripper
    
    # Crypto/currency
    r'mine\s',                       # mining
    r'miner\s',                      # mining
    r'crypto\s',                     # crypto
    
    # Data exfiltration
    r'curl\s+.*\|\s+(bash|sh)',     # curl pipe to shell
    r'wget\s+.*\|\s+(bash|sh)',     # wget pipe to shell
    r'curl\s+.*-o\s+/s3/',          # Curl download to S3 (potential exfil)
    r'wget\s+.*-O\s+/s3/',          # Wget download to S3
    
    # Encoded commands
    r'base64\s+-d',                 # Base64 decode (often used in attacks)
    r'xxd\s+-r',                    # Hex decode
    r'openssl\s+enc',               # OpenSSL encryption
    
    # Database commands
    r'mysql\s+-e\s+.*DROP\s+DATABASE',  # Database drop
    r'psql\s+-c\s+.*DROP\s+DATABASE',   # PostgreSQL drop
    
    # Process manipulation
    r'kill\s+-9\s+0',               # Kill init
    r'killall\s+',                  # Kill all (too broad)
    r'pkill\s+-u\s+root',           # Kill root processes
    r'renice\s+-n\s+-\d',           # Negative renice
    
    # Mount operations
    r'mount\s+-o\s+remount',        # Remount dangerous
    r'umount\s+/',                  # Unmount root
    
    # Firewall modifications
    r'iptables\s+-F',               # Flush firewall
    r'iptables\s+-X',               # Delete firewall chains
    r'ufw\s+(disable|reset)',       # UFW dangerous
    
    # System updates (can cause issues)
    r'update-grub',                 # Boot loader update
    r'update-initramfs',            # Initramfs update
    r'grub-install',                # GRUB install
]

# Allow stderr redirection - this is safe!
# The pattern above no longer blocks >/dev/null or > /dev/null