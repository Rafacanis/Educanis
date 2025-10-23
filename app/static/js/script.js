document.addEventListener('DOMContentLoaded', () => {
    
    // --- LÓGICA DAS FLASH MESSAGES ---
    const flashMessages = document.querySelectorAll('.flash-messages .alert');
    flashMessages.forEach(msg => {
        // Adiciona um listener para fechar ao clicar
        msg.addEventListener('click', () => {
            msg.style.opacity = '0';
            msg.style.transition = 'opacity 0.3s ease-out, transform 0.3s ease-out';
            msg.style.transform = 'translateY(-20px)';
            msg.addEventListener('transitionend', () => msg.remove());
        });
        
        // Remove automaticamente após 5 segundos
        setTimeout(() => {
            if (msg) {
                msg.style.opacity = '0';
                msg.style.transition = 'opacity 0.5s ease-out, transform 0.5s ease-out';
                msg.style.transform = 'translateY(-20px)';
                msg.addEventListener('transitionend', () => msg.remove());
            }
        }, 5000); // 5 segundos
    });

    // --- LÓGICA DA PÁGINA DE EDIÇÃO MANUAL FOI REMOVIDA ---

});