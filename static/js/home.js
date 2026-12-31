// =========================================================
// LEGAL EASE HOME PAGE ANIMATIONS
// =========================================================


// =========================================================
// STICKY NAVBAR
// =========================================================

const navbar = document.querySelector(".navbar");

window.addEventListener("scroll", () => {

    if (!navbar) return;

    if (window.scrollY > 80) {

        navbar.classList.add("navbar-scrolled");

    } else {

        navbar.classList.remove("navbar-scrolled");

    }

});


// =========================================================
// SCROLL REVEAL
// =========================================================

const revealElements =
    document.querySelectorAll(".reveal");


const revealObserver =
    new IntersectionObserver(

        (entries) => {

            entries.forEach((entry) => {

                if (entry.isIntersecting) {

                    entry.target.classList.add("active");

                }

            });

        },

        {
            threshold: 0.15
        }

    );


revealElements.forEach((element) => {

    revealObserver.observe(element);

});


// =========================================================
// PRACTICE AREA ANIMATION
// =========================================================

const practiceSection =
    document.querySelector(".practice");


if (practiceSection) {

    const practiceObserver =
        new IntersectionObserver(

            (entries) => {

                entries.forEach((entry) => {

                    if (entry.isIntersecting) {

                        practiceSection.classList.add("active");

                    }

                });

            },

            {
                threshold:0.2
            }

        );


    practiceObserver.observe(practiceSection);

}


// =========================================================
// WHY US ANIMATION
// =========================================================

const whySection =
    document.querySelector(".why-us");


if (whySection) {

    const whyObserver =
        new IntersectionObserver(

            (entries) => {

                entries.forEach((entry) => {

                    if (entry.isIntersecting) {

                        whySection.classList.add("active");

                    }

                });

            },

            {
                threshold:0.2
            }

        );


    whyObserver.observe(whySection);

}


// =========================================================
// CTA ANIMATION
// =========================================================

const ctaSection =
    document.querySelector(".cta");


if (ctaSection) {

    const ctaObserver =
        new IntersectionObserver(

            (entries) => {

                entries.forEach((entry) => {

                    if (entry.isIntersecting) {

                        ctaSection.classList.add("active");

                    }

                });

            },

            {
                threshold:0.2
            }

        );


    ctaObserver.observe(ctaSection);

}


// =========================================================
// FAQ ANIMATION
// =========================================================

const faqSection =
    document.querySelector(".faq");


if (faqSection) {

    const faqObserver =
        new IntersectionObserver(

            (entries) => {

                entries.forEach((entry) => {

                    if (entry.isIntersecting) {

                        faqSection.classList.add("active");

                    }

                });

            },

            {
                threshold:0.2
            }

        );


    faqObserver.observe(faqSection);

}


// =========================================================
// SMOOTH SCROLL
// =========================================================

document
    .querySelectorAll('a[href^="#"]')
    .forEach((anchor) => {

        anchor.addEventListener("click", function(e) {

            const target =
                document.querySelector(
                    this.getAttribute("href")
                );

            if (target) {

                e.preventDefault();

                target.scrollIntoView({

                    behavior:"smooth",

                    block:"start"

                });

            }

        });

    });


// =========================================================
// IMAGE PARALLAX EFFECT
// =========================================================

window.addEventListener("scroll", () => {

    const images =
        document.querySelectorAll(
            ".about-image img, .office-image img"
        );

    images.forEach((image) => {

        const rect =
            image.getBoundingClientRect();

        const windowHeight =
            window.innerHeight;

        if (
            rect.top < windowHeight &&
            rect.bottom > 0
        ) {

            const movement =
                (windowHeight / 2 - rect.top) * 0.03;

            image.style.transform =
                `translateY(${movement}px)`;

        }

    });

});