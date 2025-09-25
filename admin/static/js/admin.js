// Admin panel JavaScript

// Alpine.js global state
function adminApp() {
    return {
        // Sidebar state
        sidebarOpen: false,

        // User menu state
        userMenuOpen: false,

        // Search state
        searchOpen: false,

        // Notifications
        notifications: [],

        // Theme
        darkMode: false,

        // Initialize
        init() {
            // Load theme preference
            this.darkMode = localStorage.getItem('darkMode') === 'true';
            this.updateTheme();

            // Load notifications
            this.loadNotifications();

            // Set up HTMX listeners
            this.setupHTMX();
        },

        // Theme management
        toggleDarkMode() {
            this.darkMode = !this.darkMode;
            localStorage.setItem('darkMode', this.darkMode);
            this.updateTheme();
        },

        updateTheme() {
            if (this.darkMode) {
                document.documentElement.classList.add('dark');
            } else {
                document.documentElement.classList.remove('dark');
            }
        },

        // Notifications
        addNotification(type, message, duration = 5000) {
            const notification = {
                id: Date.now(),
                type: type, // success, error, warning, info
                message: message,
                timestamp: new Date()
            };

            this.notifications.push(notification);

            // Auto remove after duration
            if (duration > 0) {
                setTimeout(() => {
                    this.removeNotification(notification.id);
                }, duration);
            }
        },

        removeNotification(id) {
            this.notifications = this.notifications.filter(n => n.id !== id);
        },

        loadNotifications() {
            // Load notifications from server/localStorage
            // This is a placeholder for real implementation
        },

        // Form helpers
        confirmDelete(message = 'Tem certeza que deseja deletar este item?') {
            return confirm(message);
        },

        // Search functionality
        performSearch(query) {
            if (!query || query.length < 2) return;

            // Update URL with search parameter
            const url = new URL(window.location);
            url.searchParams.set('search', query);
            window.location.href = url.toString();
        },

        clearSearch() {
            const url = new URL(window.location);
            url.searchParams.delete('search');
            window.location.href = url.toString();
        },

        // HTMX setup
        setupHTMX() {
            // Add loading indicators
            document.body.addEventListener('htmx:beforeRequest', (e) => {
                this.showLoading();
            });

            document.body.addEventListener('htmx:afterRequest', (e) => {
                this.hideLoading();

                // Handle response messages
                if (e.detail.xhr.status >= 200 && e.detail.xhr.status < 300) {
                    this.addNotification('success', 'Operação realizada com sucesso');
                } else if (e.detail.xhr.status >= 400) {
                    this.addNotification('error', 'Erro ao realizar operação');
                }
            });

            document.body.addEventListener('htmx:responseError', (e) => {
                this.hideLoading();
                this.addNotification('error', 'Erro de conexão');
            });
        },

        // Loading states
        showLoading() {
            // Show global loading indicator
            const loader = document.getElementById('global-loader');
            if (loader) {
                loader.classList.remove('hidden');
            }
        },

        hideLoading() {
            // Hide global loading indicator
            const loader = document.getElementById('global-loader');
            if (loader) {
                loader.classList.add('hidden');
            }
        },

        // Utility functions
        formatDate(date) {
            return new Date(date).toLocaleDateString('pt-BR');
        },

        formatDateTime(date) {
            return new Date(date).toLocaleString('pt-BR');
        },

        // Form validation
        validateForm(formElement) {
            const requiredFields = formElement.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.classList.add('form-error');
                    isValid = false;
                } else {
                    field.classList.remove('form-error');
                    field.classList.add('form-success');
                }
            });

            return isValid;
        },

        // Copy to clipboard
        async copyToClipboard(text) {
            try {
                await navigator.clipboard.writeText(text);
                this.addNotification('success', 'Copiado para a área de transferência');
            } catch (err) {
                this.addNotification('error', 'Erro ao copiar');
            }
        },

        // Table utilities
        selectAllRows() {
            const checkboxes = document.querySelectorAll('input[type="checkbox"][data-row-select]');
            const masterCheckbox = document.querySelector('input[type="checkbox"][data-select-all]');

            checkboxes.forEach(checkbox => {
                checkbox.checked = masterCheckbox.checked;
            });
        },

        getSelectedRows() {
            const checkboxes = document.querySelectorAll('input[type="checkbox"][data-row-select]:checked');
            return Array.from(checkboxes).map(cb => cb.value);
        },

        // Bulk actions
        async bulkAction(action, selectedIds) {
            if (selectedIds.length === 0) {
                this.addNotification('warning', 'Nenhum item selecionado');
                return;
            }

            if (!confirm(`Executar ação "${action}" em ${selectedIds.length} item(s)?`)) {
                return;
            }

            // Implement bulk action logic here
            console.log('Bulk action:', action, selectedIds);
        }
    };
}

// Global utilities
window.adminUtils = {
    // Format currency
    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    },

    // Format number
    formatNumber(value) {
        return new Intl.NumberFormat('pt-BR').format(value);
    },

    // Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Throttle function
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Add any global event listeners here

    // Handle form submissions with confirmation
    document.addEventListener('submit', function(e) {
        if (e.target.hasAttribute('data-confirm')) {
            const message = e.target.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        }
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-auto-hide');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});