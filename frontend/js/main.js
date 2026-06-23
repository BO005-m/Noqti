/* ========================================
   Noqti - Main JavaScript
   ======================================== */

// ========================================
// Translations
// ========================================
const translations = {
    ar: {
        appName: "نقطي",
        tagline: "من الصورة إلى التقرير",
        home: "الرئيسية",
        features: "المميزات",
        login: "تسجيل الدخول",
        signup: "إنشاء حساب",
        startNow: "ابدأ الآن",
        learnMore: "اعرف المزيد",
        dashboard: "لوحة التحكم",
        upload: "رفع صورة",
        analytics: "التحليلات",
        reports: "التقارير",
        settings: "الإعدادات",
        logout: "تسجيل الخروج",
        totalClasses: "عدد الفصول",
        totalStudents: "عدد الطلاب",
        processedSheets: "الورقات المعالجة",
        recentActivity: "النشاط الأخير",
        welcomeBack: "مرحبًا بعودتك!",
        uploadGradeSheet: "رفع ورقة الدرجات",
        dragDropHere: "اسحب وأفلت الصورة هنا",
        orClick: "أو انقر لاختيار ملف",
        supportedFormats: "الصيغ المدعومة: JPG, PNG, PDF",
        uploadBtn: "رفع",
        processing: "جاري المعالجة...",
        validateData: "التحقق من البيانات",
        classAnalytics: "تحليلات الفصل",
        generateReport: "إنشاء تقرير",
        downloadReport: "تحميل التقرير",
        viewAll: "عرض الكل",
        profile: "الملف الشخصي",
        language: "اللغة",
        password: "كلمة المرور",
        email: "البريد الإلكتروني",
        name: "الاسم",
        save: "حفظ",
        cancel: "إلغاء",
        feature1Title: "معالجة OCR",
        feature1Desc: "تحويل صور ورقات الدرجات إلى بيانات رقمية بذكاء",
        feature2Title: "تحليل متقدم",
        feature2Desc: "تحليلات تفصيلية لأداء الطلاب والفصول",
        feature3Title: "تقارير احترافية",
        feature3Desc: "إنشاء تقارير PDF جاهزة للمشاركة",
        ctaTitle: "جاهز لتبسيط إدارة الدرجات؟",
        ctaDesc: "انضم إلى مئات المعلمين الذين يستخدمون نقطي",
        footerRights: "© 2024 نقطي. جميع الحقوق محفوظة.",
        
        // New Keys
        pwdRequirements: "متطلبات كلمة المرور:",
        reqLen: "8 أحرف على الأقل",
        reqUpper: "حرف كبير واحد على الأقل",
        reqLower: "حرف صغير واحد على الأقل",
        reqDigit: "رقم واحد على الأقل",
        reqSpecial: "رمز خاص واحد على الأقل (!@#$%^&*)",
        operation: "العملية",
        class: "الفصل",
        date: "التاريخ",
        uploadGradeSheetRow: "رفع ورقة درجات",
        generateReportRow: "إنشاء تقرير",
        analyzeDataRow: "تحليل بيانات",
        class10: "الصف العاشر",
        class11: "الصف الحادي عشر",
        class12: "الصف الثاني عشر",
        today: "اليوم",
        yesterday: "أمس",
        twoDaysAgo: "منذ يومين",
        uploadNewGradeSheet: "رفع ورقة درجات جديدة",
        generateNewReport: "إنشاء تقرير جديد",
        chooseClass: "اختر الفصل",
        previousReports: "التقارير السابقة",
        reportClass10: "تقرير الصف العاشر",
        reportClass11: "تقرير الصف الحادي عشر",
        createdDate: "تم إنشاؤه:",
        overallAverage: "المعدل العام",
        highestGrade: "أعلى درجة",
        lowestGrade: "أدنى درجة",
        successRate: "معدل النجاح",
        gradeDistribution: "توزيع الدرجات",
        averageEvolution: "تطور المعدل",
        top5Students: "أفضل 5 طلاب",
        recentReports: "التقارير الأخيرة",
        january: "يناير",
        february: "فبراير",
        march: "مارس",
        april: "أبريل",
        may: "مايو",
        june: "يونيو",
        totalStudentsLabel: "إجمالي الطلاب",
        saveChanges: "حفظ التغييرات",
        yourAccount: "حسابك",
        arabic: "العربية",
        french: "الفرنسية",
        english: "الإنجليزية",
        confirmLogout: "هل أنت متأكد من تسجيل الخروج؟",
        uploadSuccess: "تم رفع الملف بنجاح!",
        uploadFail: "فشل الرفع",
        reportSuccess: "تم إنشاء التقرير بنجاح!"
    },
    fr: {
        appName: "Noqti",
        tagline: "De l'image au rapport",
        home: "Accueil",
        features: "Fonctionnalités",
        login: "Connexion",
        signup: "S'inscrire",
        startNow: "Commencer",
        learnMore: "En savoir plus",
        dashboard: "Tableau de bord",
        upload: "Télécharger",
        analytics: "Analytiques",
        reports: "Rapports",
        settings: "Paramètres",
        logout: "Déconnexion",
        totalClasses: "Total des classes",
        totalStudents: "Total des élèves",
        processedSheets: "Feuilles traitées",
        recentActivity: "Activité récente",
        welcomeBack: "Bon retour !",
        uploadGradeSheet: "Télécharger une feuille de notes",
        dragDropHere: "Glissez-déposez l'image ici",
        orClick: "ou cliquez pour choisir un fichier",
        supportedFormats: "Formats supportés : JPG, PNG, PDF",
        uploadBtn: "Télécharger",
        processing: "Traitement en cours...",
        validateData: "Valider les données",
        classAnalytics: "Analytiques de la classe",
        generateReport: "Générer un rapport",
        downloadReport: "Télécharger le rapport",
        viewAll: "Voir tout",
        profile: "Profil",
        language: "Langue",
        password: "Mot de passe",
        email: "E-mail",
        name: "Nom",
        save: "Enregistrer",
        cancel: "Annuler",
        feature1Title: "Traitement OCR",
        feature1Desc: "Convertissez intelligemment les images de feuilles de notes en données numériques",
        feature2Title: "Analyse avancée",
        feature2Desc: "Analytiques détaillées des performances des élèves et des classes",
        feature3Title: "Rapports professionnels",
        feature3Desc: "Générez des rapports PDF prêts à partager",
        ctaTitle: "Prêt à simplifier la gestion des notes ?",
        ctaDesc: "Rejoignez des centaines d'enseignants qui utilisent Noqti",
        footerRights: "© 2024 Noqti. Tous droits réservés.",
        
        // New Keys
        pwdRequirements: "Exigences du mot de passe :",
        reqLen: "Au moins 8 caractères",
        reqUpper: "Au moins une lettre majuscule",
        reqLower: "Au moins une lettre minuscule",
        reqDigit: "Au moins un chiffre",
        reqSpecial: "Au moins un caractère spécial (!@#$%^&*)",
        operation: "Opération",
        class: "Classe",
        date: "Date",
        uploadGradeSheetRow: "Téléchargement d'une feuille",
        generateReportRow: "Génération d'un rapport",
        analyzeDataRow: "Analyse des données",
        class10: "10ème année",
        class11: "11ème année",
        class12: "12ème année",
        today: "Aujourd'hui",
        yesterday: "Hier",
        twoDaysAgo: "Il y a 2 jours",
        uploadNewGradeSheet: "Télécharger une nouvelle feuille",
        generateNewReport: "Générer un nouveau rapport",
        chooseClass: "Choisir une classe",
        previousReports: "Rapports précédents",
        reportClass10: "Rapport de la 10ème",
        reportClass11: "Rapport de la 11ème",
        createdDate: "Créé le :",
        overallAverage: "Moyenne générale",
        highestGrade: "Note maximale",
        lowestGrade: "Note minimale",
        successRate: "Taux de réussite",
        gradeDistribution: "Distribution des notes",
        averageEvolution: "Évolution de la moyenne",
        top5Students: "Top 5 des élèves",
        recentReports: "Rapports récents",
        january: "Janvier",
        february: "Février",
        march: "Mars",
        april: "Avril",
        may: "Mai",
        june: "Juin",
        totalStudentsLabel: "Total des élèves",
        saveChanges: "Enregistrer les modifications",
        yourAccount: "Votre compte",
        arabic: "Arabe",
        french: "Français",
        english: "Anglais",
        confirmLogout: "Êtes-vous sûr de vouloir vous déconnecter ?",
        uploadSuccess: "Fichier téléchargé avec succès !",
        uploadFail: "Échec du téléchargement",
        reportSuccess: "Rapport généré avec succès !"
    },
    en: {
        appName: "Noqti",
        tagline: "From Image to Report",
        home: "Home",
        features: "Features",
        login: "Log In",
        signup: "Sign Up",
        startNow: "Start Now",
        learnMore: "Learn More",
        dashboard: "Dashboard",
        upload: "Upload",
        analytics: "Analytics",
        reports: "Reports",
        settings: "Settings",
        logout: "Log Out",
        totalClasses: "Total Classes",
        totalStudents: "Total Students",
        processedSheets: "Processed Sheets",
        recentActivity: "Recent Activity",
        welcomeBack: "Welcome back!",
        uploadGradeSheet: "Upload Grade Sheet",
        dragDropHere: "Drag and drop the image here",
        orClick: "or click to select a file",
        supportedFormats: "Supported formats: JPG, PNG, PDF",
        uploadBtn: "Upload",
        processing: "Processing...",
        validateData: "Validate Data",
        classAnalytics: "Class Analytics",
        generateReport: "Generate Report",
        downloadReport: "Download Report",
        viewAll: "View All",
        profile: "Profile",
        language: "Language",
        password: "Password",
        email: "Email",
        name: "Name",
        save: "Save",
        cancel: "Cancel",
        feature1Title: "OCR Processing",
        feature1Desc: "Intelligently convert grade sheet images to digital data",
        feature2Title: "Advanced Analysis",
        feature2Desc: "Detailed analysis of student and class performance",
        feature3Title: "Professional Reports",
        feature3Desc: "Generate print-ready PDF reports",
        ctaTitle: "Ready to simplify grade management?",
        ctaDesc: "Join hundreds of teachers using Noqti",
        footerRights: "© 2024 Noqti. All rights reserved.",
        
        // New Keys
        pwdRequirements: "Password requirements:",
        reqLen: "At least 8 characters",
        reqUpper: "At least one uppercase letter",
        reqLower: "At least one lowercase letter",
        reqDigit: "At least one digit",
        reqSpecial: "At least one special character (!@#$%^&*)",
        operation: "Operation",
        class: "Class",
        date: "Date",
        uploadGradeSheetRow: "Uploaded grade sheet",
        generateReportRow: "Generated report",
        analyzeDataRow: "Analyzed data",
        class10: "Grade 10",
        class11: "Grade 11",
        class12: "Grade 12",
        today: "Today",
        yesterday: "Yesterday",
        twoDaysAgo: "2 days ago",
        uploadNewGradeSheet: "Upload a new grade sheet",
        generateNewReport: "Generate new report",
        chooseClass: "Select Class",
        previousReports: "Previous Reports",
        reportClass10: "Grade 10 Report",
        reportClass11: "Grade 11 Report",
        createdDate: "Created on:",
        overallAverage: "Overall Average",
        highestGrade: "Highest Grade",
        lowestGrade: "Lowest Grade",
        successRate: "Success Rate",
        gradeDistribution: "Grade Distribution",
        averageEvolution: "Average Evolution",
        top5Students: "Top 5 Students",
        recentReports: "Recent Reports",
        january: "January",
        february: "February",
        march: "March",
        april: "April",
        may: "May",
        june: "June",
        totalStudentsLabel: "Total Students",
        saveChanges: "Save Changes",
        yourAccount: "Your Account",
        arabic: "Arabic",
        french: "French",
        english: "English",
        confirmLogout: "Are you sure you want to log out?",
        uploadSuccess: "File uploaded successfully!",
        uploadFail: "Upload failed",
        reportSuccess: "Report generated successfully!"
    }
};

// ========================================
// State Management
// ========================================
let currentLang = localStorage.getItem('noqti_lang') || 'ar';
let currentUser = JSON.parse(localStorage.getItem('noqti_user') || 'null');

// ========================================
// Language Functions
// ========================================
function setLanguage(lang) {
    currentLang = lang;
    localStorage.setItem('noqti_lang', lang);
    
    // Set HTML dir and lang
    const html = document.documentElement;
    html.setAttribute('dir', lang === 'ar' ? 'rtl' : 'ltr');
    html.setAttribute('lang', lang);
    
    // Update text content
    updateTranslations();
}

function updateTranslations() {
    const t = translations[currentLang];
    if (!t) return;
    
    // Update all elements with data-i18n
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (t[key]) {
            el.textContent = t[key];
        }
    });
    
    // Update inputs with data-i18n-placeholder
    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        if (t[key]) {
            el.placeholder = t[key];
        }
    });
    
    // Update lang selector dropdown values if they exist
    document.querySelectorAll('.lang-selector').forEach(sel => {
        sel.value = currentLang;
    });
    
    // Update legacy lang toggle button if it exists
    const langToggle = document.querySelector('.lang-toggle');
    if (langToggle) {
        langToggle.textContent = currentLang === 'ar' ? 'FR' : 'عربي';
    }
}

function toggleLanguage() {
    if (currentLang === 'ar') {
        setLanguage('fr');
    } else if (currentLang === 'fr') {
        setLanguage('en');
    } else {
        setLanguage('ar');
    }
}

// ========================================
// Utility Functions
// ========================================
function showNotification(message, type = 'info') {
    const colors = {
        success: 'var(--color-success)',
        error: 'var(--color-error)',
        warning: 'var(--color-warning)',
        info: 'var(--color-primary)'
    };
    
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${colors[type]};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 10px 15px rgba(0,0,0,0.1);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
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
    // Set initial language
    setLanguage(currentLang);
    
    // Add click listeners
    document.addEventListener('click', (e) => {
        // Language toggle
        if (e.target.classList.contains('lang-toggle')) {
            e.preventDefault();
            toggleLanguage();
        }
        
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

    // Add change listeners for dropdown selector
    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('lang-selector')) {
            setLanguage(e.target.value);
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
