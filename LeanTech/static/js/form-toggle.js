document.addEventListener('DOMContentLoaded', function() {
    const signInForm = document.getElementById('signInForm');
    const registerForm = document.querySelector('.register-box');
    const showRegisterBtn = document.getElementById('showRegister');
    const showLoginBtn = document.getElementById('showLogin');

    function switchForms(hideForm, showForm) {
        hideForm.classList.add('slide-out');
        
        setTimeout(() => {
            hideForm.style.display = 'none';
            showForm.style.display = 'block';
            hideForm.classList.remove('slide-out');
            showForm.classList.add('slide-in');
            
            setTimeout(() => {
                showForm.classList.remove('slide-in');
            }, 500);
        }, 500);
    }

    showRegisterBtn.addEventListener('click', function(e) {
        e.preventDefault();
        switchForms(signInForm, registerForm);
    });

    showLoginBtn.addEventListener('click', function(e) {
        e.preventDefault();
        switchForms(registerForm, signInForm);
    });
}); 