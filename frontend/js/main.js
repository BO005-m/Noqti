/* ========================================
   Noqti - Main JavaScript & FR/AR i18n
   ======================================== */

(function () {
    const AR_DICT = {
        // Brand & Shell
        'Plateforme Éducative': 'منصة تعليمية',
        'Déconnexion': 'تسجيل الخروج',
        'Tableau de bord': 'لوحة التحكم',
        'Extraction Photo': 'استخراج الصور',
        'Analyses & Notes': 'التحليلات والنتائج',
        'Rapports & Documents': 'التقارير والوثائق',
        'Paramètres': 'الإعدادات',
        'Tableau de bord global': 'لوحة القيادة الشاملة',
        'Extraction de copies': 'استخراج الأوراق',
        'Statistiques & Rendement': 'الإحصائيات والمردودية',
        'Rapports Institutionnels': 'التقارير المؤسساتية',
        'Paramètres & Administration': 'الإعدادات والإدارة',
        'Espace Enseignant': 'فضاء الأستاذ',
        'Espace Direction': 'فضاء الإدارة',
        'Enseignant': 'أستاذ',
        "Directeur d'établissement": 'مدير المؤسسة',
        'Utilisateur': 'مستخدم',
        'Rechercher un élève, une classe, un devoir…': 'ابحث عن تلميذ أو قسم أو فرض…',
        'Rechercher un enseignant, une classe, un élève, un rapport…': 'ابحث عن أستاذ أو قسم أو تلميذ أو تقرير…',
        'Aide': 'مساعدة',
        'Notifications': 'الإشعارات',
        'Bascule FR / AR': 'تبديل اللغة FR / AR',
        "Centre d'aide : bientôt disponible": 'مركز المساعدة: قريباً',
        'Aucune nouvelle notification': 'لا توجد إشعارات جديدة',

        // Page Titles
        'Tableau de bord | Noqti': 'لوحة التحكم | نقطي',
        'Extraction Photo | Noqti': 'استخراج الصور | نقطي',
        'Analyses & Notes | Noqti': 'التحليلات والنتائج | نقطي',
        'Rapports | Noqti': 'التقارير | نقطي',
        'Paramètres | Noqti': 'الإعدادات | نقطي',
        'Connexion | Noqti': 'تسجيل الدخول | نقطي',
        'Inscription | Noqti': 'إنشاء حساب | نقطي',

        // Dashboard
        'Bonjour 👋': 'مرحباً 👋',
        "Voici l'aperçu de votre activité pédagogique.": 'فيما يلي نظرة عامة على نشاطك التربوي.',
        "Voici l'aperçu de votre progression, de vos classes et de vos résultats pédagogiques.": 'فيما يلي ملخص تقدمك وأقسامك ونتائجك التربوية.',
        "Vue d'ensemble de la réussite scolaire, du suivi des enseignants et des rapports d'établissement.": 'نظرة شاملة على النجاح المدرسي ومتابعة الأساتذة وتقارير المؤسسة.',
        'Classes assignées': 'الأقسام المسندة',
        "Classes de l'établissement": 'أقسام المؤسسة',
        'Élèves suivis': 'التلاميذ المتابعون',
        'Élèves enregistrés': 'التلاميذ المسجلون',
        'Copies extraites via IA': 'الأوراق المستخرجة بالذكاء الاصطناعي',
        'Feuilles validées': 'الأوراق المصادق عليها',
        'Moyenne générale': 'المعدل العام',
        'Sur 20': 'على 20',
        'Aucune classe': 'لا يوجد أي قسم',
        'Aucune note disponible': 'لا توجد نقط متاحة',
        'Aucune note disponible pour le moment.': 'لا توجد نقط متاحة حالياً.',
        'Suivi des Classes': 'متابعة الأقسام',
        'Suivi des Classes — Moyenne Générale': 'متابعة الأقسام — المعدل العام',
        'Évolution de la Moyenne Générale par Niveau': 'تطور المعدل العام حسب المستوى',
        "Suivi d'Activité Pédagogique": 'متابعة النشاط التربوي',
        'Analyses & Recommandations IA': 'تحليلات وتوصيات الذكاء الاصطناعي',
        'Chargement des analyses…': 'جاري تحميل التحليلات…',
        'Aucune donnée analysée pour le moment. Importez des copies pour générer des recommandations.': 'لا توجد بيانات محللة حالياً. قم برفع أوراق النقط لتوليد التوصيات.',
        '+ Nouveau scan / Rapport': '+ مسح جديد / تقرير',
        'Analyser': 'تحليل',
        'Exporter le Rapport Annuel': 'تصدير التقرير السنوي',
        'Configuration': 'الإعدادات',
        'Classe': 'القسم',
        'Niveau': 'المستوى',
        'Élèves': 'التلاميذ',
        'Moyenne': 'المعدل',
        'Statut': 'الحالة',
        'Date': 'التاريخ',
        'Actions': 'الإجراءات',
        'Aucune donnée disponible': 'لا توجد بيانات متاحة',
        'Aucune classe enregistrée': 'لا يوجد أي قسم مسجل',
        'Dernières extractions': 'آخر عمليات الاستخراج',
        'Aucune extraction': 'لا توجد عمليات استخراج',
        'Actions rapides': 'إجراءات سريعة',
        'Scanner un lot de copies': 'مسح مجموعة أوراق',
        'Analyser les notes': 'تحليل النقط',
        'Exporter vers le bulletin': 'تصدير إلى بيان النقط',
        'Gérer les classes': 'إدارة الأقسام',
        'En attente': 'قيد الانتظار',
        'À jour': 'ممتاز',
        'À surveiller': 'يستحق المتابعة',
        'Soutien requis': 'يحتاج دعماً',
        'Point fort général': 'نقطة القوة الرئيسية',
        'Lacune identifiée': 'نقطة تحتاج تحسيناً',
        'Taux de réussite global': 'نسبة النجاح الإجمالية',

        // Upload page
        "Scannez une feuille de notes : l'IA extrait les notes, vous les validez en un clic.": 'امسح ورقة النقط: يستخرج الذكاء الاصطناعي النقط وتصادق عليها بنقرة واحدة.',
        'Upload': 'رفع صورة',
        'Historique': 'السجل',
        'Importer une feuille de notes': 'استيراد ورقة نقط',
        'Choisir la classe': 'اختر القسم',
        'Chargement des classes…': 'جاري تحميل الأقسام…',
        'Choisir la classe…': 'اختر القسم…',
        'Erreur de chargement': 'خطأ في التحميل',
        "Glissez-déposez l'image ici": 'اسحب وأفلت الصورة هنا',
        'ou cliquez pour sélectionner un fichier': 'أو انقر لاختيار ملف',
        'Formats supportés : JPG, PNG': 'الصيغ المدعومة: JPG، PNG',
        'Formats supportés : JPG, PNG, WEBP': 'الصيغ المدعومة: JPG، PNG، WEBP',
        'Uploader': 'رفع ومعالجة',
        'Traitement…': 'جاري المعالجة…',
        'Annuler': 'إلغاء',
        'Traitement OCR en cours… Extraction des notes': 'جاري استخراج النقط عبر OCR…',
        'Terminé !': 'تم بنجاح!',
        'Notes extraites': 'النقط المستخرجة',
        'Enregistrer': 'حفظ',
        'Valider les notes': 'المصادقة على النقط',
        'Nom': 'الاسم',
        'Modifier': 'تعديل',
        'Historique des uploads': 'سجل الرفع',
        'Tout supprimer': 'حذف الكل',
        'Suppression en cours…': 'جاري الحذف…',
        'Examens': 'الامتحانات',
        'Chargement…': 'جاري التحميل…',
        'Aucun upload effectué': 'لم يتم رفع أي ملف',
        'Supprimer': 'حذف',
        'Uploadé': 'تم الرفع',
        'Prêt à valider': 'جاهز للمصادقة',
        'Validé': 'تمت المصادقة',
        'Traitement': 'قيد المعالجة',
        'Erreur': 'خطأ',
        'Notes enregistrées': 'تم حفظ النقط',
        'Notes validées avec succès': 'تمت المصادقة على النقط بنجاح',
        'Suppression réussie': 'تم الحذف بنجاح',
        'Historique entièrement supprimé': 'تم حذف السجل بالكامل',

        // Analytics page
        'Distribution des notes, moyennes par examen et meilleurs élèves.': 'توزيع النقط، معدلات الامتحانات، وأفضل التلاميذ.',
        "Filtres d'analyse": 'مرشحات التحليل',
        "Choisir l'examen": 'اختر الامتحان',
        "Sélectionnez d'abord une classe": 'اختر قسماً أولاً',
        'Total des élèves': 'مجموع التلاميذ',
        'Élèves évalués': 'التلاميذ المقيمون',
        'Note maximale': 'أعلى نقطة',
        'Note minimale': 'أدنى نقطة',
        'Taux de réussite': 'نسبة النجاح',
        'Élèves ≥ 10/20': 'تلاميذ ≥ 10/20',
        'Distribution des notes': 'توزيع النقط',
        'Moyenne par examen': 'المعدل حسب الامتحان',
        'Top 5 des élèves': 'أفضل 5 تلاميذ',
        'Sélectionnez une classe pour afficher le classement': 'اختر قسماً لعرض الترتيب',
        'Aucun examen': 'لا يوجد أي امتحان',
        "Erreur lors du chargement des analyses": 'خطأ أثناء تحميل التحليلات',

        // Reports page
        'Générez des rapports pédagogiques PDF à partir des notes extraites.': 'أنشئ تقارير تربوية بصيغة PDF انطلاقاً من النقط المستخرجة.',
        'Générer un rapport': 'إنشاء تقرير',
        "Générer le PDF de l'examen": 'توليد ملف PDF للامتحان',
        'Télécharger le rapport global de classe': 'تحميل التقرير الشامل للقسم',
        'Comment utiliser': 'كيفية الاستخدام',
        'Choisir une classe': 'اختر قسماً',
        'Sélectionnez la classe concernée par le rapport.': 'حدد القسم المعني بالتقرير.',
        'Choisir un examen': 'اختر امتحاناً',
        "Les examens disponibles s'affichent automatiquement.": 'تظهر الامتحانات المتوفرة تلقائياً.',
        'Générer le PDF': 'توليد ملف PDF',
        'Le rapport est téléchargé et prêt à partager.': 'يتم تحميل التقرير ويكون جاهزاً للمشاركة.',
        'Chargement des examens…': 'جاري تحميل الامتحانات…',
        'Aucun examen pour cette classe': 'لا يوجد أي امتحان لهذا القسم',
        'Erreur de chargement des examens': 'خطأ في تحميل الامتحانات',
        'Veuillez choisir une classe et un examen': 'يرجى اختيار قسم وامتحان',
        'Veuillez choisir une classe': 'يرجى اختيار قسم',
        'Rapport généré avec succès': 'تم إنشاء التقرير بنجاح',
        'Rapport global généré avec succès': 'تم إنشاء التقرير الشامل بنجاح',

        // Settings page
        'Gérez votre profil, vos classes et votre compte.': 'إدارة ملفك الشخصي وأقسامك وحسابك.',
        'Profil': 'الملف الشخصي',
        'Email': 'البريد الإلكتروني',
        'Votre compte': 'حسابك',
        'Session active sur la plateforme éducative Noqti.': 'جلسة نشطة على منصة نقطي التعليمية.',
        'Se déconnecter': 'تسجيل الخروج',
        'Gestion des classes': 'إدارة الأقسام',
        'Créer une nouvelle classe': 'إنشاء قسم جديد',
        'Nom de la classe': 'اسم القسم',
        'Année scolaire': 'السنة الدراسية',
        'Créer la classe': 'إنشاء القسم',
        'Liste des classes': 'قائمة الأقسام',
        'Année': 'السنة',
        'Aucune classe': 'لا يوجد أي قسم',
        'Profil mis à jour': 'تم تحديث الملف الشخصي',
        'Classe créée avec succès': 'تم إنشاء القسم بنجاح',
        'Classe mise à jour': 'تم تحديث القسم',
        'Classe supprimée': 'تم حذف القسم',
        'Le nom de la classe est requis': 'اسم القسم مطلوب',
        'Le nom doit contenir au moins 2 caractères': 'يجب أن يحتوي الاسم على حرفين على الأقل',
        'Utilisateur introuvable': 'المستخدم غير موجود',

        // Landing & Login
        'Accueil': 'الرئيسية',
        'Fonctionnalités': 'المميزات',
        'Connexion': 'تسجيل الدخول',
        'Créer un compte': 'إنشاء حساب',
        'Commencer': 'ابدأ الآن',
        'En savoir plus': 'اعرف المزيد',
        'Traitement OCR': 'معالجة الصور OCR',
        'Analyse avancée': 'تحليل متقدم',
        'Rapports professionnels': 'تقارير احترافية',
        'Content de vous revoir': 'مرحباً بعودتك',
        'Mot de passe': 'كلمة المرور',
        'Confirmer le mot de passe': 'تأكيد كلمة المرور',
        "S'inscrire": 'تسجيل',
        'Se connecter': 'دخول'
    };

    const DYNAMIC_PATTERNS = [
        [/^Bonjour,\s*(.+?)\s*!\s*👋$/, (m) => `مرحباً، ${m[1]}! 👋`],
        [/^Basée sur (\d+) classe\(s\)$/, (m) => `استناداً إلى ${m[1]} قسم`],
        [/^(\d+) examen\(s\)$/, (m) => `${m[1]} امتحان`],
        [/^Meilleure moyenne en $/, () => 'أفضل معدل في '],
        [/^Difficultés en $/, () => 'صعوبات في '],
        [/^(.+?)% des élèves atteignent la moyenne \(10\/20\)\.$/, (m) => `${m[1]}% من التلاميذ يحققون المعدل (10/20).`],
        [/^(.+?)\/20 sur l'ensemble des classes suivies\.$/, (m) => `${m[1]}/20 في مجموع الأقسام المتابعة.`]
    ];

    function getLang() {
        const saved = localStorage.getItem('noqti_lang');
        return saved === 'ar' ? 'ar' : 'fr';
    }

    function translateString(frText, lang) {
        if (!frText || lang !== 'ar') return frText;
        const leading = frText.match(/^\s*/)[0];
        const trailing = frText.match(/\s*$/)[0];
        const core = frText.trim();
        if (!core) return frText;
        if (Object.prototype.hasOwnProperty.call(AR_DICT, core)) {
            return leading + AR_DICT[core] + trailing;
        }
        for (let i = 0; i < DYNAMIC_PATTERNS.length; i++) {
            const match = core.match(DYNAMIC_PATTERNS[i][0]);
            if (match) {
                return leading + DYNAMIC_PATTERNS[i][1](match) + trailing;
            }
        }
        return frText;
    }

    let isApplying = false;
    let observer = null;

    function applyTranslationsToRoot(root, lang) {
        if (!root) return;
        const targetLang = lang || getLang();
        isApplying = true;
        try {
            if (typeof document.title === 'string') {
                if (!document.documentElement._frTitle) {
                    document.documentElement._frTitle = document.title;
                }
                document.title = translateString(document.documentElement._frTitle, targetLang);
            }

            const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
            let node;
            while ((node = walker.nextNode())) {
                const parentTag = node.parentElement ? node.parentElement.tagName : '';
                if (parentTag === 'SCRIPT' || parentTag === 'STYLE') continue;
                if (node.parentElement && node.parentElement.classList.contains('topbar-lang')) continue;
                if (node._frOriginal === undefined) {
                    node._frOriginal = node.nodeValue;
                }
                const nextVal = translateString(node._frOriginal, targetLang);
                if (node.nodeValue !== nextVal) {
                    node.nodeValue = nextVal;
                }
            }

            if (root.querySelectorAll) {
                root.querySelectorAll('[placeholder], [title]').forEach((el) => {
                    if (el.hasAttribute('placeholder')) {
                        if (el.dataset.frPlaceholder === undefined) {
                            el.dataset.frPlaceholder = el.getAttribute('placeholder');
                        }
                        el.setAttribute('placeholder', translateString(el.dataset.frPlaceholder, targetLang));
                    }
                    if (el.hasAttribute('title')) {
                        if (el.dataset.frTitle === undefined) {
                            el.dataset.frTitle = el.getAttribute('title');
                        }
                        el.setAttribute('title', translateString(el.dataset.frTitle, targetLang));
                    }
                });
            }
        } finally {
            isApplying = false;
        }
    }

    function applyLanguageAttributes(lang) {
        document.documentElement.lang = lang;
        document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
        document.querySelectorAll('[data-lang-opt]').forEach(function (el) {
            el.classList.toggle('active', el.getAttribute('data-lang-opt') === lang);
        });
    }

    function setLang(lang) {
        const nextLang = lang === 'ar' ? 'ar' : 'fr';
        localStorage.setItem('noqti_lang', nextLang);
        applyLanguageAttributes(nextLang);
        if (window.noqtiLayout && typeof window.noqtiLayout.render === 'function') {
            window.noqtiLayout.render();
        }
        applyTranslationsToRoot(document.body, nextLang);
        window.dispatchEvent(new CustomEvent('noqti:langchange', { detail: { lang: nextLang } }));
    }

    function toggleLang() {
        setLang(getLang() === 'ar' ? 'fr' : 'ar');
    }

    window.noqtiI18n = {
        getLang: getLang,
        setLang: setLang,
        toggleLang: toggleLang,
        t: function (text) {
            return translateString(text, getLang());
        },
        apply: function (root) {
            applyTranslationsToRoot(root || document.body, getLang());
        }
    };

    applyLanguageAttributes(getLang());

    document.addEventListener('DOMContentLoaded', function () {
        applyLanguageAttributes(getLang());
        applyTranslationsToRoot(document.body, getLang());
        observer = new MutationObserver(function () {
            if (isApplying) return;
            applyTranslationsToRoot(document.body, getLang());
        });
        observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    });
})();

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

    const translated = window.noqtiI18n ? window.noqtiI18n.t(message) : message;
    const notification = document.createElement('div');
    notification.className = 'noqti-notification';
    notification.style.background = colors[type] || colors.info;
    notification.textContent = translated;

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
