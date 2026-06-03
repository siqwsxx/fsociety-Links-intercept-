import sys
import requests
import threading
from datetime import datetime
from urllib.parse import urljoin, urlparse
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel,
    QLineEdit, QPushButton, QTextEdit, QCheckBox, QSpinBox, QComboBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor

class InterceptThread(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def __init__(self, url, timeout, verify_ssl):
        super().__init__()
        self.url = url
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.running = True
        
        # Páginas comuns a testar
        self.pages = [
            # Admin e Dashboard
            'admin', 'admin.php', 'admin.html', 'admin/index.php', 'admin/login.php',
            'dashboard', 'dashboard.php', 'dashboard.html', 'dashboard/index.php',
            'panel', 'panel.php', 'panel.html', 'cpanel', 'control',
            'administrator', 'administrator.php', 'admin_panel',
            'moderator', 'moderator.php', 'moderation',
            'superadmin', 'superadmin.php', 'super-admin',
            
            # Login e Autenticação
            'login', 'login.php', 'login.html', 'login/index.php',
            'signin', 'signin.php', 'signin.html', 'sign-in',
            'auth', 'auth.php', 'authentication', 'authenticate',
            'user/login', 'user/signin', 'user/auth',
            'member/login', 'member/auth',
            
            # Usuários e Contas
            'users', 'users.php', 'users.html', 'user', 'user.php',
            'user/list', 'user/profile', 'members', 'members.php',
            'account', 'account.php', 'accounts', 'profile', 'my-profile',
            'user-management', 'user-list',
            
            # Configurações
            'config', 'config.php', 'config.html', 'configuration',
            'settings', 'settings.php', 'settings.html', 'preferences',
            'system-settings', 'admin-settings', 'site-settings',
            
            # Banco de Dados e Arquivos
            'database', 'database.php', 'db', 'db.php', 'database.sql',
            'backup', 'backup.php', 'backup.sql', 'backups', 'backup/index.php',
            'restore', 'restore.php', 'sql', 'phpmyadmin', 'adminer',
            
            # APIs
            'api', 'api.php', 'api.html', 'api/v1', 'api/v2', 'api/index.php',
            'rest', 'rest.php', 'rest-api', 'webservice', 'service',
            
            # Upload e Download
            'upload', 'upload.php', 'uploads', 'files', 'file',
            'download', 'download.php', 'downloads', 'file-manager',
            'media', 'media.php', 'gallery', 'images',
            
            # Instalação e Setup
            'install', 'install.php', 'installer', 'setup', 'setup.php',
            'wizard', 'firstrun', 'initial-setup', 'deploy',
            
            # Arquivos Sensíveis
            '.env', '.git', '.gitignore', '.htaccess', '.htpasswd',
            'web.config', 'config.json', 'settings.json',
            'secrets', 'secrets.php', 'credentials', 'keys.php',
            
            # WordPress
            'wp-admin', 'wp-login.php', 'wp-content', 'wp-includes',
            'wordpress/wp-admin', 'wp', 'wp-json', 'wp-json/wp/v2',
            
            # Joomla
            'administrator', 'components', 'modules', 'plugins',
            'joomla', 'index.php?view=admin',
            
            # Drupal
            'admin', 'admin/config', 'user/login', 'node', 'taxonomy',
            
            # Testes e Debug
            'test', 'test.php', 'test.html', 'debug', 'debug.php',
            'test-page', 'testing', 'tmp', 'temp', 'temporary',
            'phpinfo', 'phpinfo.php', 'info.php', 'version',
            
            # Logs e Relatórios
            'logs', 'log', 'log.php', 'logs.php', 'error-log',
            'report', 'reports', 'report.php', 'analytics',
            'activity', 'activity-log', 'audit-log',
            
            # Painel de Controle
            'control', 'control.php', 'control-panel', 'console',
            'terminal', 'shell', 'cmd', 'command',
            
            # Áreas Restritas
            'private', 'private.php', 'private.html', 'restricted',
            'secret', 'secret.php', 'secret.html', 'confidential',
            'internal', 'internal.php', 'staff', 'employee',
            
            # Comercial
            'cart', 'cart.php', 'checkout', 'payment', 'payments',
            'order', 'orders', 'order.php', 'invoice', 'invoices',
            'customer', 'customers', 'customer.php', 'client',
            'product', 'products', 'catalog', 'store',
            
            # Social/CMS
            'post', 'posts', 'page', 'pages', 'article', 'articles',
            'comment', 'comments', 'forum', 'forums', 'blog',
            'news', 'news.php', 'press', 'release',
            
            # E-mail e Comunicação
            'mail', 'mail.php', 'email', 'email.php', 'message',
            'message.php', 'contact', 'contact.php', 'form',
            'newsletter', 'subscribe', 'unsubscribe',
            
            # Segurança
            'security', 'security.php', 'firewall', 'ids', 'waf',
            'intrusion', 'antivirus', 'malware', 'scan',
            
            # Monitoramento
            'monitor', 'monitoring', 'status', 'health', 'performance',
            'traffic', 'bandwidth', 'cpu', 'memory', 'disk',
            
            # Administração
            'manage', 'manage.php', 'manager', 'administration',
            'admin-tools', 'tools', 'utilities', 'services',
            
            # Diretos e Pastas Comuns
            'public_html', 'html', 'www', 'site', 'website',
            'app', 'application', 'src', 'lib', 'libraries',
            'include', 'includes', 'class', 'classes',
            'function', 'functions', 'helper', 'helpers',
            
            # Outros
            'readme', 'readme.txt', 'readme.md', 'license', 'license.txt',
            'changelog', 'changelog.txt', 'version.txt', 'about',
            'robots.txt', 'sitemap', 'sitemap.xml',
        ]

    def run(self):
        self.log_signal.emit("=" * 60)
        self.log_signal.emit("🔍 FSOCIETY LINKS INTERCEPT - Analisando Vulnerabilidades")
        self.log_signal.emit("=" * 60 + "\n")
        
        # Validar URL
        if not self.url.startswith(('http://', 'https://')):
            self.url = 'http://' + self.url
            
        self.log_signal.emit(f"🎯 Alvo: {self.url}")
        self.log_signal.emit(f"⏱️  Timeout: {self.timeout}s")
        self.log_signal.emit(f"🔐 Verificar SSL: {self.verify_ssl}\n")
        self.log_signal.emit("Testando páginas...\n")
        
        found_pages = []
        blocked_pages = []
        error_pages = []
        
        for i, page in enumerate(self.pages):
            if not self.running:
                break
                
            try:
                test_url = urljoin(self.url, page)
                
                try:
                    response = requests.get(
                        test_url,
                        timeout=self.timeout,
                        verify=self.verify_ssl,
                        allow_redirects=True
                    )
                    
                    status = response.status_code
                    
                    if status == 200:
                        self.log_signal.emit(f"✅ [{status}] {page}")
                        found_pages.append((page, status))
                    elif status in [301, 302, 303, 307, 308]:
                        self.log_signal.emit(f"🔀 [{status}] {page} (Redirecionado)")
                    elif status == 403:
                        self.log_signal.emit(f"🚫 [{status}] {page} (Proibido)")
                        blocked_pages.append((page, status))
                    elif status == 404:
                        self.log_signal.emit(f"❌ [{status}] {page}")
                    else:
                        self.log_signal.emit(f"⚠️  [{status}] {page}")
                        
                except requests.exceptions.Timeout:
                    self.log_signal.emit(f"⏳ [TIMEOUT] {page}")
                    error_pages.append((page, "Timeout"))
                except requests.exceptions.ConnectionError:
                    self.log_signal.emit(f"🌐 [ERRO CONEXÃO] {page}")
                    error_pages.append((page, "Connection Error"))
                    
            except Exception as e:
                self.log_signal.emit(f"❗ [ERRO] {page}: {str(e)}")
                error_pages.append((page, str(e)))
        
        # Resumo
        self.log_signal.emit("\n" + "=" * 60)
        self.log_signal.emit("📊 RESUMO DA ANÁLISE")
        self.log_signal.emit("=" * 60)
        self.log_signal.emit(f"✅ Páginas Encontradas (200): {len(found_pages)}")
        self.log_signal.emit(f"🚫 Páginas Bloqueadas (403): {len(blocked_pages)}")
        self.log_signal.emit(f"❌ Páginas Não Encontradas (404): {len(self.pages) - len(found_pages) - len(blocked_pages)}")
        self.log_signal.emit(f"⏳ Erros de Conexão: {len(error_pages)}")
        
        if found_pages:
            self.log_signal.emit("\n🚨 PÁGINAS DESPROTEGIDAS ENCONTRADAS:")
            for page, status in found_pages:
                full_url = urljoin(self.url, page)
                self.log_signal.emit(f"   → {full_url}")
        
        if blocked_pages:
            self.log_signal.emit("\n⚠️  PÁGINAS COM RESTRIÇÃO (403):")
            for page, status in blocked_pages:
                full_url = urljoin(self.url, page)
                self.log_signal.emit(f"   → {full_url}")
        
        self.log_signal.emit("\n" + "=" * 60)
        self.log_signal.emit("🏁 Análise Concluída!")
        self.log_signal.emit("=" * 60)
        
        self.finished_signal.emit()


class FSocietyLinksIntercept(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.intercept_thread = None

    def init_ui(self):
        self.setWindowTitle("FSOCIETY LINKS INTERCEPT 🔍")
        self.setGeometry(100, 100, 900, 700)
        
        # Estilo
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0a0e27;
            }
            QLabel {
                color: #00ff41;
                font-family: Courier New;
                font-size: 11px;
            }
            QLineEdit, QSpinBox, QComboBox {
                background-color: #1a1f3a;
                color: #00ff41;
                border: 2px solid #00ff41;
                border-radius: 5px;
                padding: 5px;
                font-family: Courier New;
                selection-background-color: #00ff41;
                selection-color: #0a0e27;
            }
            QPushButton {
                background-color: #00ff41;
                color: #0a0e27;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-weight: bold;
                font-family: Courier New;
            }
            QPushButton:hover {
                background-color: #00dd33;
            }
            QPushButton:pressed {
                background-color: #00aa22;
            }
            QTextEdit {
                background-color: #0f1425;
                color: #00ff41;
                border: 2px solid #00ff41;
                border-radius: 5px;
                font-family: Courier New;
                font-size: 10px;
            }
            QCheckBox {
                color: #00ff41;
                font-family: Courier New;
            }
        """)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        
        # Logo
        try:
            logo_label = QLabel()
            pixmap = QPixmap("c:\\Users\\elias\\Downloads\\tanonimos.jpg")
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaledToWidth(150, Qt.SmoothTransformation)
                logo_label.setPixmap(scaled_pixmap)
                logo_label.setAlignment(Qt.AlignCenter)
                main_layout.addWidget(logo_label)
                main_layout.addSpacing(10)
        except:
            pass
        
        # Título
        title_label = QLabel("🔓 FSOCIETY LINKS INTERCEPT")
        title_font = QFont("Courier New", 14, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        subtitle_label = QLabel("Teste de Vulnerabilidades - Interceptador de Links Desprotegidos")
        subtitle_font = QFont("Courier New", 9)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(subtitle_label)
        
        main_layout.addSpacing(10)
        
        # Input URL
        url_layout = QHBoxLayout()
        url_label = QLabel("URL do Alvo:")
        url_label.setFixedWidth(100)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("exemplo.com ou https://exemplo.com")
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        main_layout.addLayout(url_layout)
        
        # Configurações
        config_layout = QHBoxLayout()
        
        timeout_label = QLabel("Timeout (s):")
        timeout_label.setFixedWidth(100)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setValue(5)
        self.timeout_spin.setMinimum(1)
        self.timeout_spin.setMaximum(30)
        self.timeout_spin.setFixedWidth(60)
        config_layout.addWidget(timeout_label)
        config_layout.addWidget(self.timeout_spin)
        
        config_layout.addSpacing(20)
        
        self.verify_ssl_check = QCheckBox("Verificar SSL")
        self.verify_ssl_check.setChecked(True)
        config_layout.addWidget(self.verify_ssl_check)
        
        config_layout.addStretch()
        
        main_layout.addLayout(config_layout)
        main_layout.addSpacing(10)
        
        # Botões
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("▶️ INICIAR ANÁLISE")
        self.start_button.setFixedHeight(35)
        self.start_button.clicked.connect(self.start_intercept)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("⏹️  PARAR")
        self.stop_button.setFixedHeight(35)
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_intercept)
        button_layout.addWidget(self.stop_button)
        
        self.clear_button = QPushButton("🗑️ LIMPAR")
        self.clear_button.setFixedHeight(35)
        self.clear_button.clicked.connect(self.clear_output)
        button_layout.addWidget(self.clear_button)
        
        main_layout.addLayout(button_layout)
        main_layout.addSpacing(10)
        
        # Output
        output_label = QLabel("📋 Resultado da Análise:")
        main_layout.addWidget(output_label)
        
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        main_layout.addWidget(self.output_text)
        
        central_widget.setLayout(main_layout)

    def start_intercept(self):
        url = self.url_input.text().strip()
        
        if not url:
            self.output_text.setText("❌ Por favor, insira uma URL!")
            return
        
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.url_input.setEnabled(False)
        self.timeout_spin.setEnabled(False)
        self.verify_ssl_check.setEnabled(False)
        
        self.intercept_thread = InterceptThread(
            url,
            self.timeout_spin.value(),
            self.verify_ssl_check.isChecked()
        )
        self.intercept_thread.log_signal.connect(self.append_log)
        self.intercept_thread.finished_signal.connect(self.on_finished)
        self.intercept_thread.start()

    def stop_intercept(self):
        if self.intercept_thread and self.intercept_thread.running:
            self.intercept_thread.running = False
            self.intercept_thread.wait()
            self.output_text.append("\n\n⛔ Análise Interrompida pelo Usuário!")

    def on_finished(self):
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.url_input.setEnabled(True)
        self.timeout_spin.setEnabled(True)
        self.verify_ssl_check.setEnabled(True)

    def append_log(self, message):
        self.output_text.append(message)

    def clear_output(self):
        self.output_text.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FSocietyLinksIntercept()
    window.show()
    sys.exit(app.exec_())
