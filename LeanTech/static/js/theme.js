// Theme setting function
function setTheme(themeName) {
    localStorage.setItem('theme', themeName);
    document.documentElement.setAttribute('data-theme', themeName);
    document.cookie = `theme=${themeName}; path=/; max-age=31536000`; // 1 year expiry
}

// Theme toggle function
function toggleTheme() {
    if (localStorage.getItem('theme') === 'light') {
        setTheme('dark');
    } else {
        setTheme('light');
    }
}

// Initialize theme
(function () {
    // Check localStorage first, then cookie, default to dark
    const savedTheme = localStorage.getItem('theme') || 
                      document.cookie.split('; ').find(row => row.startsWith('theme='))?.split('=')[1] || 
                      'dark';
    
    setTheme(savedTheme);
})();

// Add event listener after DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    const checkbox = document.getElementById('checkbox');
    
    checkbox.addEventListener('change', function() {
        toggleTheme();
    });
});