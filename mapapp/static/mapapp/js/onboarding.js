// onboarding.js
// -------------------------
// This module handles the interest onboarding quiz for new or returning users.
// It dynamically loads and displays a modal that asks users a series of "Would you rather..." 
// style questions using randomly selected interest tags.
//
// When the user completes the quiz, their selected interests are submitted to the server,
// and the UI is updated in-place: saved events and interest dropdowns are refreshed, 
// and a Toast notification shows a summary.

let onboardingIndex = 0;
let onboardingAnswers = [];
let usedTagIds = new Set(); // Track which tags have already been shown in quiz
let questionGroups = []; // Holds 3 randomized question groups of tag objects

/**
 * Open the onboarding modal.
 * Closes account modal if open, loads modal content, parses tag data, and begins quiz flow.
 */
export function openOnboardingModal() {
    if (typeof window.closeAccountPopup === 'function') {
        window.closeAccountPopup();
    }

    if (document.querySelector('.onboarding-overlay')) return;

    fetch(window.ONBOARDING_MODAL_URL)
        .then(res => res.text())
        .then(html => {
            const overlay = document.createElement('div');
            overlay.className = 'onboarding-overlay fade-in';
            overlay.innerHTML = html;
            document.body.appendChild(overlay);

            document.querySelector('.sidebar-left')?.classList.add('hidden');
            document.querySelector('.sidebar-right')?.classList.add('hidden');
            document.querySelector('#map')?.classList.add('blurred');

            const tagScript = document.getElementById('tag-data');
            if (tagScript) {
                try {
                    window.TAG_CHOICES = JSON.parse(tagScript.textContent);
                } catch (err) {
                    console.error("Failed to parse tag data:", err);
                    window.TAG_CHOICES = [];
                }
            }

            console.log("Loaded TAG_CHOICES:", window.TAG_CHOICES);

            // Generate and randomize 3 question groups
            questionGroups = generateQuestionGroups(window.TAG_CHOICES);

            bindOnboardingEvents();
            showNextQuestion();
        })
        .catch(err => {
            console.log('Error loading onboarding modals:', err);
        });
}

/**
 * Close the onboarding modal and clean up state.
 */
function closeOnboardingModal() {
    const overlay = document.querySelector('.onboarding-overlay');
    if (overlay) {
        overlay.classList.remove('fade-in');
        overlay.classList.add('fade-out');
        setTimeout(() => {
            overlay.remove();
            document.querySelector('.sidebar-left')?.classList.remove('hidden');
            document.querySelector('.sidebar-right')?.classList.remove('hidden');
            document.querySelector('#map')?.classList.remove('blurred');
        }, 300);

        onboardingIndex = 0;
        onboardingAnswers = [];
        usedTagIds.clear();
        questionGroups = [];
    }
}

/**
 * Bind modal button actions: next question and close.
 */
function bindOnboardingEvents() {
    $(document).off('change', 'input[name="quiz-choice"]');
    $(document).on('change', 'input[name="quiz-choice"]', function () {
        $('#next-onboarding').fadeIn(200);
    });

    $(document).off('click', '#next-onboarding');
    $(document).on('click', '#next-onboarding', function () {
        const selected = $('input[name="quiz-choice"]:checked').val();
        if (!selected) return;

        onboardingAnswers.push(parseInt(selected));

        if (onboardingAnswers.length === 3) {
            submitAnswers();
        } else {
            onboardingIndex++;
            showNextQuestion();
        }
    });

    $(document).off('click', '#close-onboarding');
    $(document).on('click', '#close-onboarding', closeOnboardingModal);
}

/**
 * Generates 3 random non-overlapping question pairs from the tag list
 */
function generateQuestionGroups(tags) {
    const shuffled = shuffle(tags).slice(0, 8); // Ensure exactly 8 unique tags

    // Split into 3 groups: [3, 3, 2]
    const groups = [
        shuffled.slice(0, 3),
        shuffled.slice(3, 6),
        shuffled.slice(6, 8)
    ];

    groups.flat().forEach(tag => usedTagIds.add(tag.id));

    return groups;
}

/**
 * Show the next onboarding quiz question using pre-built tag pairs
 */
function showNextQuestion() {
    const box = document.querySelector('#onboarding-question-box');
    const choicesEl = box.querySelector('.choices');

    const group = questionGroups[onboardingIndex];
    if (!group || group.length === 0) {
        console.error("No more tag groups to show.");
        return;
    }

    const tagPrompts = {
        "Live Music & Performance": "🎶 Catch a student band or DJ under the stars?",
        "Art & Culture": "🎭 Explore a gallery exhibit or student theater show?",
        "Career & Professional Growth": "💼 Attend a resume workshop or internship fair?",
        "Health & Wellness": "🧘 Relax with yoga on the Horseshoe or join a mindfulness group?",
        "Lectures & Speeches": "🎤 Hear from inspiring guest speakers or faculty panels?",
        "Social & Community": "🏘️ Meet new people at student org mixers or community cookouts?",
        "Food & Drink": "🍕 Try a pop-up food truck or midnight breakfast event?",
        "Miscellaneous": "🧩 Go to a quirky event like trivia, gaming, or crafts?"
    };

    // If it's the first screen, show immediately
    if (onboardingIndex === 0) {
        choicesEl.innerHTML = group
            .map(tag => `
            <label style="display:block; margin-top: 0.5em;">
                <input type="radio" name="quiz-choice" value="${tag.id}">
                ${tagPrompts[tag.tag] || tag.tag}
            </label>
        `).join('');

        const nextBtn = document.getElementById('next-onboarding');
        if (nextBtn) $(nextBtn).hide();

        box.classList.add('fade-slide-in-right');
    } else {
        // Animate fade-out first
        box.classList.remove('fade-slide-in-right');
        box.classList.add('fade-slide-out-left');

        setTimeout(() => {
            choicesEl.innerHTML = group
                .map(tag => `
                <label style="display:block; margin-top: 0.5em;">
                    <input type="radio" name="quiz-choice" value="${tag.id}">
                    ${tagPrompts[tag.tag] || tag.tag}
                </label>
            `).join('');

            const nextBtn = document.getElementById('next-onboarding');
            if (nextBtn) $(nextBtn).hide();

            box.classList.remove('fade-slide-out-left');
            box.classList.add('fade-slide-in-right');
        }, 300);
    }
}



    /**
     * Submit the selected onboarding interests and update the UI accordingly.
     */
    function submitAnswers() {
        $.post(window.ONBOARDING_SUBMIT_URL, {
            csrfmiddlewaretoken: window.CSRF_TOKEN,
            interests: onboardingAnswers
        }).done(response => {
            window.USER_INTEREST_TAG_IDS = onboardingAnswers.map(Number);
            closeOnboardingModal();

            Toastify({
                text: `🎉 Based on your choices, you seem to like ${response.summary}! Feel free to look around and find some events!`,
                duration: 13000,
                gravity: "top",
                position: "center",
                className: "toastify-custom",
                close: true
            }).showToast();

            const profileTab = document.querySelector('#profile-tab');
            if (profileTab) {
                $.get(window.ACCOUNT_MODAL_URL, function (html) {
                    const temp = document.createElement('div');
                    temp.innerHTML = html;
                    const updated = temp.querySelector('#profile-tab ul');
                    if (updated) {
                        profileTab.querySelector('ul').innerHTML = updated.innerHTML;
                    }
                });
            }

            const accountOverlay = document.querySelector('.account-overlay');
            if (accountOverlay) {
                $.get(window.ACCOUNT_MODAL_URL, function (html) {
                    const temp = document.createElement('div');
                    temp.innerHTML = html;

                    const newSelect = temp.querySelector('#interests-select');
                    const currentSelect = accountOverlay.querySelector('#interests-select');
                    if (newSelect && currentSelect) {
                        currentSelect.innerHTML = newSelect.innerHTML;

                        $(currentSelect).select2({
                            placeholder: "Select up to 3 interests",
                            maximumSelectionLength: 3,
                            width: '100%',
                            dropdownAutoWidth: true,
                            closeOnSelect: true,
                            dropdownParent: $('#interests-form'),
                            minimumResultsForSearch: Infinity
                        });
                    }

                    const closeBtn = accountOverlay.querySelector('#close-account-popup');
                    if (closeBtn) {
                        closeBtn.textContent = "Save and Close";
                    }
                });
            }

            window.dispatchEvent(new CustomEvent('filterEventsNow', {
                detail: { preserveView: true }
            }));
        });
    }

    /**
     * Shuffle an array randomly (fisher-Yates variant)
     */
    function shuffle(array) {
        return array
            .map(value => ({ value, sort: Math.random() }))
            .sort((a, b) => a.sort - b.sort)
            .map(({ value }) => value);
    }
