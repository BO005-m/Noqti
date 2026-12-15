/* ========================================
   Noqti - Main JavaScript
   (i18n supprimé : page statique en français uniquement)
   ======================================== */

// ========================================
// Utility Functions
// ========================================
function showNotification(message, type = 'info') {
    const colors = {
        success: 'var(--color-success)',
        error: 'var(--color-error)',
        warning: 'var(--color-warning)',
        info: 'var(--navy-700)'
    };

    const notification = document.createElement('div');
    notification.className = 'noqti-notification';
    notification.style.background = colors[type] || colors.info;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.25s ease';
        setTimeout(() => notification.remove(), 250);
    }, 3000);
}

// ========================================
// Sidebar Toggle (Mobile)
// ========================================
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) {
        sidebar.classList.toggle('open');
    }
}

// ========================================
// Initialize on Load
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    // Add click listeners
    document.addEventListener('click', (e) => {
        // Sidebar toggle
        if (e.target.closest('.menu-toggle')) {
            e.preventDefault();
            toggleSidebar();
        }

        // Close sidebar when clicking outside on mobile
        const sidebar = document.querySelector('.sidebar');
        if (sidebar && sidebar.classList.contains('open') && !e.target.closest('.sidebar') && !e.target.closest('.menu-toggle')) {
            sidebar.classList.remove('open');
        }
    });
});

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);
