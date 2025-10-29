document.addEventListener("DOMContentLoaded", function() {
    const alerts = document.querySelectorAll('.django-message');
    if (alerts.length > 0) {
        alerts.forEach(alert => {
            alert.classList.add('visible');
            setTimeout(() => alert.classList.remove('visible'), 3000);
        });
    }
});
