/*=========================================
        FAQ ACCORDION
=========================================*/

const faqs = document.querySelectorAll(".faq");

faqs.forEach((faq) => {

    const question = faq.querySelector(".question");

    question.addEventListener("click", () => {

        /* Close Other FAQs */

        faqs.forEach((item) => {

            if(item !== faq){

                item.classList.remove("active");

                item.querySelector(".answer").style.maxHeight = null;

            }

        });

        /* Toggle Current FAQ */

        faq.classList.toggle("active");

        const answer = faq.querySelector(".answer");

        if(faq.classList.contains("active")){

            answer.style.maxHeight = answer.scrollHeight + "px";

        }
        else{

            answer.style.maxHeight = null;

        }

    });

});