/* ========================================
   Noqti - Shared Layout (role-aware shell)
   Renders the navy sidebar + white topbar used by every
   dashboard page. Include this after main.js / auth.js and
   place <aside id="app-sidebar" class="sidebar"></aside> and
   <header id="app-topbar" class="topbar"></header> in the page.
   ======================================== */

(function () {
    'use strict';

    // ---- Inline SVG icons ----
    const ICONS = {
        grid: '<rect x="3" y="3" width="7" height="7" rx="1"></rect><rect x="14" y="3" width="7" height="7" rx="1"></rect><rect x="14" y="14" width="7" height="7" rx="1"></rect><rect x="3" y="14" width="7" height="7" rx="1"></rect>',
        scan: '<path d="M3 7V5a2 2 0 0 1 2-2h2"></path><path d="M17 3h2a2 2 0 0 1 2 2v2"></path><path d="M21 17v2a2 2 0 0 1-2 2h-2"></path><path d="M7 21H5a2 2 0 0 1-2-2v-2"></path><line x1="7" y1="12" x2="17" y2="12"></line><line x1="7" y1="8" x2="17" y2="8"></line><line x1="7" y1="16" x2="13" y2="16"></line>',
        chart: '<line x1="12" y1="20" x2="12" y2="10"></line><line x1="18" y1="20" x2="18" y2="4"></line><line x1="6" y1="20" x2="6" y2="16"></line>',
        file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="9" y1="13" x2="15" y2="13"></line><line x1="9" y1="17" x2="13" y2="17"></line>',
        gear: '<circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.6a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>',
        logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line>',
        search: '<circle cx="11" cy="11" r="7"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line>',
        bell: '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path>',
        help: '<circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line>',
        menu: '<line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line>'
    };

    function svg(name, size) {
        const s = size || 20;
        return '<svg xmlns="http://www.w3.org/2000/svg" width="' + s + '" height="' + s +
            '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
            'stroke-linecap="round" stroke-linejoin="round">' + (ICONS[name] || '') + '</svg>';
    }

    // ---- Navigation per role ----
    const NAV_TEACHER = [
        { key: 'dashboard', href: 'dashboard.html', label: 'Tableau de bord', sub: 'Dashboard', icon: 'grid' },
        { key: 'upload', href: 'upload.html', label: 'Extraction Photo', sub: 'Scan & Extract', icon: 'scan' },
        { key: 'analytics', href: 'analytics.html', label: 'Analyses & Notes', sub: 'Grades & Analytics', icon: 'chart' },
        { key: 'reports', href: 'reports.html', label: 'Rapports & Documents', sub: 'Reports & Docs', icon: 'file' },
        { key: 'settings', href: 'settings.html', label: 'Paramètres', sub: 'Settings', icon: 'gear' }
    ];

    const NAV_DIRECTOR = [
        { key: 'dashboard', href: 'dashboard.html', label: 'Tableau de bord global', sub: 'Overview', icon: 'grid' },
        { key: 'upload', href: 'upload.html', label: "Extraction de copies", sub: 'Scan & Extract', icon: 'scan' },
        { key: 'analytics', href: 'analytics.html', label: 'Statistiques & Rendement', sub: 'Analytics', icon: 'chart' },
        { key: 'reports', href: 'reports.html', label: 'Rapports Institutionnels', sub: 'Reports', icon: 'file' },
        { key: 'settings', href: 'settings.html', label: 'Paramètres & Administration', sub: 'Settings', icon: 'gear' }
    ];

    const ROLE_LABEL = {
        TEACHER: { title: 'Espace Enseignant', ar: 'فضاء الأستاذ', subtitle: 'Enseignant', searchHint: 'Rechercher un élève, une classe, un devoir…' },
        DIRECTOR: { title: 'Espace Direction', ar: 'فضاء الإدارة', subtitle: "Directeur d'établissement", searchHint: "Rechercher un enseignant, une classe, un élève, un rapport…" }
    };

    function getUser() {
        try {
            return JSON.parse(localStorage.getItem('noqti_user') || 'null');
        } catch (e) {
            return null;
        }
    }

    function resolveRole(user) {
        const role = (user && user.role ? String(user.role) : '').toUpperCase();
        if (role === 'ADMIN' || role === 'SUPER_ADMIN') return 'DIRECTOR';
        return 'TEACHER';
    }

    function initials(name) {
        if (!name) return '?';
        const parts = String(name).trim().split(/\s+/).filter(Boolean);
        if (parts.length === 0) return '?';
        if (parts.length === 1) return parts[0].charAt(0);
        return parts[0].charAt(0) + parts[parts.length - 1].charAt(0);
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text == null ? '' : text;
        return div.innerHTML;
    }

    function renderSidebar(activeKey) {
        const el = document.getElementById('app-sidebar');
        if (!el) return;
        const user = getUser();
        const role = resolveRole(user);
        const items = role === 'DIRECTOR' ? NAV_DIRECTOR : NAV_TEACHER;
        const roleInfo = ROLE_LABEL[role];

        const navHtml = items.map(function (item) {
            const active = item.key === activeKey ? ' class="active"' : '';
            return '<a href="' + item.href + '"' + active + '>' +
                svg(item.icon, 20) +
                '<span class="nav-label"><span>' + item.label + '</span>' +
                '<span class="nav-sub">' + item.sub + '</span></span>' +
                '</a>';
        }).join('');

        el.innerHTML =
            '<div class="sidebar-header">' +
                '<a href="dashboard.html" class="sidebar-brand">' +
                    '<img src="assets/images/noqti-logo.png" alt="Logo Noqti">' +
                    '<span class="sidebar-brand-text">' +
                        '<span class="sidebar-brand-title">Noqti | <span class="ar">نقطي</span></span>' +
                        '<span class="sidebar-brand-sub">Plateforme Éducative</span>' +
                    '</span>' +
                '</a>' +
            '</div>' +
            '<div class="sidebar-nav">' +
                '<div class="sidebar-role" style="padding:0 0.9rem 0.8rem;color:#D4A937;font-size:0.78rem;font-weight:700;letter-spacing:0.02em;">' +
                    escapeHtml(roleInfo.title) + ' | ' + escapeHtml(roleInfo.ar) +
                '</div>' +
                navHtml +
            '</div>' +
            '<div class="sidebar-footer">' +
                '<a href="#" id="sidebar-logout">' + svg('logout', 20) + '<span>Déconnexion</span></a>' +
            '</div>';

        const logout = document.getElementById('sidebar-logout');
        if (logout) {
            logout.addEventListener('click', function (e) {
                e.preventDefault();
                window.noqtiAuth.logout();
            });
        }
    }

    function renderTopbar() {
        const el = document.getElementById('app-topbar');
        if (!el) return;
        const user = getUser();
        const role = resolveRole(user);
        const roleInfo = ROLE_LABEL[role];
        const name = (user && user.name) ? user.name : 'Utilisateur';

        const lang = window.noqtiI18n ? window.noqtiI18n.getLang() : 'fr';
        const frActive = lang === 'fr' ? ' active' : '';
        const arActive = lang === 'ar' ? ' active' : '';

        el.innerHTML =
            '<button class="menu-toggle" id="menu-toggle" aria-label="Menu">' + svg('menu', 22) + '</button>' +
            '<div class="topbar-search">' + svg('search', 18) +
                '<input type="search" id="topbar-search-input" placeholder="' + escapeHtml(roleInfo.searchHint) + '">' +
            '</div>' +
            '<div class="topbar-actions">' +
                '<button class="topbar-lang" id="topbar-lang" type="button" title="Bascule FR / AR">' +
                    '<span class="lang-opt' + frActive + '">FR</span><span class="lang-opt' + arActive + '">AR</span>' +
                '</button>' +
                '<button class="icon-btn" id="topbar-help" type="button" title="Aide">' + svg('help', 20) + '</button>' +
                '<button class="icon-btn" id="topbar-bell" type="button" title="Notifications">' + svg('bell', 20) +
                '</button>' +
                '<div class="topbar-user">' +
                    '<span class="topbar-avatar">' + escapeHtml(initials(name)) + '</span>' +
                    '<span class="topbar-user-info">' +
                        '<span class="topbar-user-name">' + escapeHtml(name) + '</span>' +
                        '<span class="topbar-user-role">' + escapeHtml(roleInfo.subtitle) + '</span>' +
                    '</span>' +
                '</div>' +
            '</div>';

        const langBtn = document.getElementById('topbar-lang');
        if (langBtn) {
            langBtn.addEventListener('click', function () {
                if (window.noqtiI18n) {
                    window.noqtiI18n.toggleLang();
                }
            });
        }

        const helpBtn = document.getElementById('topbar-help');
        if (helpBtn) {
            helpBtn.addEventListener('click', function () {
                if (window.showNotification) {
                    window.showNotification('Centre d\'aide : bientôt disponible', 'info');
                }
            });
        }

        const bellBtn = document.getElementById('topbar-bell');
        if (bellBtn) {
            bellBtn.addEventListener('click', function () {
                if (window.showNotification) {
                    window.showNotification('Aucune nouvelle notification', 'info');
                }
            });
        }

        const search = document.getElementById('topbar-search-input');
        if (search) {
            search.addEventListener('input', function () {
                filterTables(search.value.trim().toLowerCase());
            });
        }
    }

    // Light client-side filter over any table present on the page.
    function filterTables(query) {
        document.querySelectorAll('table tbody tr').forEach(function (row) {
            if (row.querySelector('[colspan]')) return; // skip placeholder rows
            if (!query) {
                row.style.display = '';
                return;
            }
            row.style.display = row.textContent.toLowerCase().indexOf(query) !== -1 ? '' : 'none';
        });
    }

    function render() {
        const page = document.body.getAttribute('data-page') || '';
        renderSidebar(page);
        renderTopbar();
    }

    window.noqtiLayout = { render: render };

    document.addEventListener('DOMContentLoaded', render);
})();
