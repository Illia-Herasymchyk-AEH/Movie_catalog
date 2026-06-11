document.addEventListener('DOMContentLoaded', () => {
    initNavbarScroll();
    initStarPicker();
    initPosterPreview();
    initOfficialRatingDisplay();
    initAutoHideMessages();
    initCardAnimations();
    initAutocomplete();
    initBarFills();
});


function initBarFills() {
    document.querySelectorAll('[data-width]').forEach(el => {
        el.style.width = el.dataset.width + '%';
    });
}


function initNavbarScroll() {
    const navbar = document.getElementById('main-navbar');
    if (!navbar) return;

    let ticking = false;
    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                if (window.scrollY > 10) {
                    navbar.classList.add('navbar--scrolled');
                } else {
                    navbar.classList.remove('navbar--scrolled');
                }
                ticking = false;
            });
            ticking = true;
        }
    });
}


function initStarPicker() {
    const picker = document.getElementById('star-picker');
    if (!picker) return;

    const stars = picker.querySelectorAll('.star-picker__star');
    const label = document.getElementById('star-picker-label');
    const targetId = picker.dataset.target;
    const hiddenInput = document.getElementById(targetId);

    const ratingLabels = ['', 'Poor', 'Fair', 'Good', 'Very Good', 'Excellent'];
    let currentRating = 0;

    if (hiddenInput && hiddenInput.value) {
        currentRating = parseInt(hiddenInput.value) || 0;
        updateStars(currentRating);
    }

    stars.forEach(star => {
        const value = parseInt(star.dataset.value);

        star.addEventListener('mouseenter', () => {
            stars.forEach(s => {
                const v = parseInt(s.dataset.value);
                if (v <= value) {
                    s.classList.add('star-picker__star--hover');
                } else {
                    s.classList.remove('star-picker__star--hover');
                }
            });
            if (label) {
                label.textContent = ratingLabels[value] || '';
                label.style.color = 'var(--color-star-filled)';
            }
        });

        star.addEventListener('click', () => {
            currentRating = value;
            if (hiddenInput) {
                hiddenInput.value = value;
            }
            updateStars(value);

            star.style.transform = 'scale(1.4)';
            setTimeout(() => {
                star.style.transform = 'scale(1.2)';
            }, 150);
        });
    });

    picker.addEventListener('mouseleave', () => {
        stars.forEach(s => s.classList.remove('star-picker__star--hover'));
        updateStars(currentRating);
    });

    function updateStars(rating) {
        stars.forEach(s => {
            const v = parseInt(s.dataset.value);
            if (v <= rating) {
                s.classList.add('star-picker__star--active');
            } else {
                s.classList.remove('star-picker__star--active');
            }
        });
        if (label) {
            if (rating > 0) {
                label.textContent = ratingLabels[rating] || '';
                label.style.color = 'var(--color-star-filled)';
            } else {
                label.textContent = 'Select a rating';
                label.style.color = '';
            }
        }
    }
}


function initPosterPreview() {
    const posterInput = document.getElementById('movie-poster-url-input');
    const previewContainer = document.getElementById('poster-preview');
    const previewImage = document.getElementById('poster-preview-image');

    if (!posterInput || !previewContainer || !previewImage) return;

    if (posterInput.value.trim()) {
        showPreview(posterInput.value.trim());
    }

    let debounceTimer;
    posterInput.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            const url = posterInput.value.trim();
            if (url) {
                showPreview(url);
            } else {
                previewContainer.style.display = 'none';
            }
        }, 500);
    });

    function showPreview(url) {
        previewImage.src = url;
        previewImage.onload = () => {
            previewContainer.style.display = 'block';
            previewContainer.style.animation = 'fadeInUp 0.3s ease';
        };
        previewImage.onerror = () => {
            previewContainer.style.display = 'none';
        };
    }
}


function initOfficialRatingDisplay() {
    const ratingInput = document.getElementById('movie-official-rating-input');
    const starsDisplay = document.getElementById('official-rating-stars');
    const textDisplay = document.getElementById('official-rating-text');

    if (!ratingInput || !starsDisplay) return;

    updateRatingDisplay(parseInt(ratingInput.value) || 0);

    ratingInput.addEventListener('input', () => {
        let value = parseInt(ratingInput.value) || 0;
        value = Math.max(0, Math.min(10, value));
        updateRatingDisplay(value);
    });

    function updateRatingDisplay(rating) {
        let html = '';
        for (let i = 1; i <= 10; i++) {
            if (i <= rating) {
                html += '<span class="star star--filled">★</span>';
            } else {
                html += '<span class="star star--empty">★</span>';
            }
        }
        starsDisplay.innerHTML = html;

        if (textDisplay) {
            if (rating > 0) {
                textDisplay.textContent = `${rating}/10`;
                textDisplay.style.color = 'var(--color-star-filled)';
            } else {
                textDisplay.textContent = 'Select a rating';
                textDisplay.style.color = '';
            }
        }
    }
}


function initAutoHideMessages() {
    const messages = document.querySelectorAll('.message');
    messages.forEach((msg, index) => {
        setTimeout(() => {
            msg.style.transition = 'all 0.4s ease';
            msg.style.opacity = '0';
            msg.style.transform = 'translateY(-8px)';
            setTimeout(() => msg.remove(), 400);
        }, 4000 + (index * 500));
    });
}


function initCardAnimations() {
    if (!('IntersectionObserver' in window)) return;

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animationPlayState = 'running';
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -40px 0px',
    });

    document.querySelectorAll('.review-card').forEach((card, i) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(16px)';
        card.style.transition = `all 0.5s cubic-bezier(0.4, 0, 0.2, 1) ${i * 0.08}s`;

        observer.observe(card);
    });

    const reviewObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                reviewObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.review-card').forEach(card => {
        reviewObserver.observe(card);
    });
}


function initAutocomplete() {
    const searchInput = document.getElementById('movie-search-input');
    const dropdown = document.getElementById('autocomplete-dropdown');

    if (!searchInput || !dropdown) return;

    let debounceTimer;
    let abortController;

    searchInput.addEventListener('input', () => {
        const query = searchInput.value.trim();

        clearTimeout(debounceTimer);

        if (!query) {
            hideDropdown();
            return;
        }

        debounceTimer = setTimeout(async () => {
            if (abortController) {
                abortController.abort();
            }
            abortController = new AbortController();

            try {
                const response = await fetch(`/movies/autocomplete/?q=${encodeURIComponent(query)}`, {
                    signal: abortController.signal
                });
                if (!response.ok) throw new Error('Network response not ok');
                const titles = await response.json();

                renderDropdown(titles);
            } catch (error) {
                if (error.name !== 'AbortError') {
                    console.error('Autocomplete fetch error:', error);
                    hideDropdown();
                }
            }
        }, 300);
    });

    function renderDropdown(titles) {
        dropdown.innerHTML = '';

        if (!titles || titles.length === 0) {
            hideDropdown();
            return;
        }

        const displayTitles = titles.slice(0, 4);

        displayTitles.forEach(title => {
            const item = document.createElement('div');
            item.className = 'autocomplete-dropdown__item';
            item.textContent = title;
            item.setAttribute('role', 'option');

            item.addEventListener('click', () => {
                searchInput.value = title;
                hideDropdown();
                searchInput.focus();
            });

            dropdown.appendChild(item);
        });

        dropdown.style.display = 'block';
    }

    function hideDropdown() {
        dropdown.innerHTML = '';
        dropdown.style.display = 'none';
    }

    document.addEventListener('click', (event) => {
        if (!searchInput.contains(event.target) && !dropdown.contains(event.target)) {
            hideDropdown();
        }
    });

    searchInput.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            hideDropdown();
        }
    });
}
