/*=========================================
        ABOUT.JS
=========================================*/

window.addEventListener("load", () => {
    document.body.classList.add("loaded");
});

/*=========================================
SCROLL REVEAL
=========================================*/

const reveals = document.querySelectorAll(
".reveal-left,.reveal-right,.reveal-up,.advocate-image,.advocate-content,.why-card,.value-card,.sweep-left,.sweep-right,.sweep-up"
);

function revealElements(){

const trigger = window.innerHeight * 0.82;

reveals.forEach(el=>{

const top = el.getBoundingClientRect().top;

if(top < trigger){

el.classList.add("show");
el.classList.add("active");

}

});

}

window.addEventListener("scroll",revealElements);

revealElements();


/*=========================================
WHY CHOOSE US CARD STAGGER
=========================================*/

const whyCards=document.querySelectorAll(".why-card");

const whyObserver=new IntersectionObserver(entries=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

entry.target.classList.add("show");

}

});

},{
threshold:.2
});

whyCards.forEach(card=>whyObserver.observe(card));


/*=========================================
CORE VALUES STAGGER
=========================================*/

const valueCards=document.querySelectorAll(".value-card");

const valueObserver=new IntersectionObserver(entries=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

entry.target.classList.add("show");

}

});

},{
threshold:.2
});

valueCards.forEach(card=>valueObserver.observe(card));


/*=========================================
LEFT RIGHT SWEEP
=========================================*/

const sweep=document.querySelectorAll(".sweep-left,.sweep-right,.sweep-up");

const sweepObserver=new IntersectionObserver(entries=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

entry.target.classList.add("show");

}

});

},{
threshold:.25
});

sweep.forEach(item=>{

sweepObserver.observe(item);

});


/*=========================================
NAVBAR BLUR
=========================================*/

const header = document.querySelector(".navbar");

window.addEventListener("scroll", () => {

    if(window.scrollY > 60){

        header.style.background = "rgba(15,23,42,0.55)";
        header.style.backdropFilter = "blur(18px)";
        header.style.webkitBackdropFilter = "blur(18px)";
        header.style.boxShadow = "0 8px 30px rgba(0,0,0,.25)";

    }else{

        header.style.background = "rgba(15,23,42,0.35)";
        header.style.backdropFilter = "blur(15px)";
        header.style.webkitBackdropFilter = "blur(15px)";
        header.style.boxShadow = "none";

    }

});
/*=========================================
PARALLAX HERO IMAGE
=========================================*/

const heroImage=document.querySelector(".hero-image img");

window.addEventListener("mousemove",(e)=>{

const x=(window.innerWidth/2-e.clientX)/40;

const y=(window.innerHeight/2-e.clientY)/40;

heroImage.style.transform=
`translate(${x}px,${y}px)`;

});


/*=========================================
PARALLAX BACKGROUND
=========================================*/

window.addEventListener("scroll",()=>{

const banner=document.querySelector(".highlight-banner");

if(banner){

const value=window.pageYOffset;

banner.style.backgroundPositionY=value*0.45+"px";

}

});


/*=========================================
CARD GLOW FOLLOW
=========================================*/

document.querySelectorAll(".why-card,.value-card").forEach(card=>{

card.addEventListener("mousemove",(e)=>{

const rect=card.getBoundingClientRect();

const x=e.clientX-rect.left;

const y=e.clientY-rect.top;

card.style.setProperty("--x",x+"px");

card.style.setProperty("--y",y+"px");

});

});


/*=========================================
BUTTON RIPPLE
=========================================*/

document.querySelectorAll("a").forEach(button=>{

button.addEventListener("mouseenter",()=>{

button.style.transition=".35s";

});

});


/*=========================================
COUNTER
=========================================*/

const counters=document.querySelectorAll("[data-count]");

const counterObserver=new IntersectionObserver(entries=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

const counter=entry.target;

const target=+counter.dataset.count;

let count=0;

const speed=target/100;

const update=()=>{

count+=speed;

if(count<target){

counter.innerHTML=Math.ceil(count);

requestAnimationFrame(update);

}else{

counter.innerHTML=target;

}

};

update();

counterObserver.unobserve(counter);

}

});

});

counters.forEach(counter=>counterObserver.observe(counter));


/*=========================================
SMOOTH ACTIVE MENU
=========================================*/

const sections=document.querySelectorAll("section");
const navLinks=document.querySelectorAll("nav ul li a");

window.addEventListener("scroll",()=>{

let current="";

sections.forEach(section=>{

const top=section.offsetTop-120;

const height=section.offsetHeight;

if(pageYOffset>=top){

current=section.getAttribute("id");

}

});

navLinks.forEach(link=>{

link.classList.remove("active");

if(link.getAttribute("href")==="#"+current){

link.classList.add("active");

}

});

});


/*=========================================
SCROLL PROGRESS BAR
=========================================*/

const progress=document.createElement("div");

progress.style.position="fixed";
progress.style.top="0";
progress.style.left="0";
progress.style.height="4px";
progress.style.background="#C9A227";
progress.style.zIndex="99999";

document.body.appendChild(progress);

window.addEventListener("scroll",()=>{

const total=document.documentElement.scrollHeight-window.innerHeight;

const progressWidth=(window.pageYOffset/total)*100;

progress.style.width=progressWidth+"%";

});


/*=========================================
FLOATING PARTICLES
=========================================*/

const banner=document.querySelector(".highlight-banner");

if(banner){

for(let i=0;i<25;i++){

const particle=document.createElement("span");

particle.classList.add("gold-particle");

particle.style.left=Math.random()*100+"%";

particle.style.animationDelay=Math.random()*8+"s";

particle.style.animationDuration=5+Math.random()*6+"s";

banner.appendChild(particle);

}

}


/*=========================================
IMAGE ZOOM ON SCROLL
=========================================*/

window.addEventListener("scroll",()=>{

document.querySelectorAll(".parallax-image img").forEach(img=>{

const rect=img.getBoundingClientRect();

const visible=1-(rect.top/window.innerHeight);

img.style.transform=`scale(${1+visible*.05})`;

});

});


/*=========================================
LOADER FADE
=========================================*/

window.onload=()=>{

document.body.classList.add("loaded");

};


/*=========================================
END
=========================================*/