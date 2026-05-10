"use client";

import { ReactLenis } from "lenis/react";
import Image from "next/image";
import React, { ComponentPropsWithoutRef, forwardRef } from "react";

const leftColumnImages = [
  {
    src: "/gallery-wuerzburg/festung-main.jpg",
    alt: "Festung Marienberg ueber dem Main in Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/alte-mainbruecke.jpg",
    alt: "Alte Mainbruecke in Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/main-panorama.jpg",
    alt: "Panorama der Altstadt und des Mainufers in Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/dom.jpg",
    alt: "St.-Kilians-Dom in Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/weinberg.jpg",
    alt: "Weinberg Wuerzburger Stein",
  },
];

const centerColumnImages = [
  {
    src: "/gallery-wuerzburg/festung-panorama.jpg",
    alt: "Panorama von Festung Marienberg, Stadt und Main",
  },
  {
    src: "/gallery-wuerzburg/residenz.jpg",
    alt: "Wuerzburger Residenz",
  },
  {
    src: "/gallery-wuerzburg/neue-universitaet.jpg",
    alt: "Hauptgebaeude der Universitaet Wuerzburg",
  },
];

const rightColumnImages = [
  {
    src: "/gallery-wuerzburg/alte-universitaet.jpg",
    alt: "Alte Universitaet in Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/tram.jpg",
    alt: "Strassenbahn in Wuerzburg am Dom",
  },
  {
    src: "/gallery-wuerzburg/residenz.jpg",
    alt: "Fassade der Wuerzburger Residenz",
  },
  {
    src: "/gallery-wuerzburg/main-panorama.jpg",
    alt: "Blick auf die Wuerzburger Altstadt",
  },
  {
    src: "/gallery-wuerzburg/weinberg.jpg",
    alt: "Wuerzburger Weinberge",
  },
];

function ImageCard({
  src,
  alt,
  className,
}: {
  src: string;
  alt: string;
  className: string;
}) {
  return (
    <figure className={`relative overflow-hidden rounded-2xl ${className}`}>
      <Image
        src={src}
        alt={alt}
        fill
        sizes="(max-width: 1024px) 100vw, 33vw"
        className="object-cover transition-transform duration-500 hover:scale-[1.03]"
      />
    </figure>
  );
}

const StickyScroll = forwardRef<HTMLElement, ComponentPropsWithoutRef<"main">>(
  ({ className = "", ...props }, ref) => {
    return (
      <ReactLenis root>
        <main
          ref={ref}
          className={`bg-[#120f0b] ${className}`.trim()}
          {...props}
        >
          <section className="relative z-10 w-full bg-[#18120d] px-4 pb-10 pt-24 md:px-6 lg:px-8">
            <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,#7c5a3b24_1px,transparent_1px),linear-gradient(to_bottom,#7c5a3b24_1px,transparent_1px)] bg-[size:52px_52px]" />
            <div className="pointer-events-none absolute inset-x-0 top-0 h-64 bg-gradient-to-b from-[#120f0b] via-[#120f0b]/85 to-transparent" />
            <div className="pointer-events-none absolute inset-x-0 bottom-0 h-56 bg-gradient-to-t from-[#120f0b] via-[#120f0b]/80 to-transparent" />

            <div className="pointer-events-none relative z-30 mx-auto mb-10 max-w-5xl text-center text-white">
              <p className="mb-4 text-sm uppercase tracking-[0.45em] text-[#d6b484]">
                Wurzburg Journal
              </p>
              <h2 className="text-4xl font-semibold leading-[1.15] tracking-tight drop-shadow-[0_8px_30px_rgba(0,0,0,0.45)] md:text-6xl 2xl:text-7xl">
                Main, Weinberge und Geschichte
                <br />
                kommen hier in einem Blick zusammen.
              </h2>
              <p className="mx-auto mt-6 max-w-2xl text-base leading-7 text-white/78 md:text-lg">
                Scrolle weiter und sieh Residenz, Festung Marienberg,
                Alte Mainbruecke und den Rhythmus des Universitaetslebens
                in einer einzigen Galerie.
              </p>
            </div>

            <div className="relative z-20 grid items-start gap-3 lg:grid-cols-12">
              <div className="grid gap-3 lg:col-span-4">
                {leftColumnImages.map((image) => (
                  <ImageCard
                    key={image.src}
                    src={image.src}
                    alt={image.alt}
                    className="h-72 md:h-96"
                  />
                ))}
              </div>

              <div className="grid gap-3 lg:sticky lg:top-[6.5rem] lg:col-span-4 lg:h-[calc(100vh-6.5rem)] lg:grid-rows-3 lg:self-start">
                {centerColumnImages.map((image) => (
                  <ImageCard
                    key={image.src}
                    src={image.src}
                    alt={image.alt}
                    className="h-72 md:h-[32rem] lg:h-full"
                  />
                ))}
              </div>

              <div className="grid gap-3 lg:col-span-4">
                {rightColumnImages.map((image) => (
                  <ImageCard
                    key={image.src}
                    src={image.src}
                    alt={image.alt}
                    className="h-72 md:h-96"
                  />
                ))}
              </div>
            </div>
          </section>

          <footer className="group relative z-20 bg-[#18120d] pt-10 text-white">
            <h2 className="bg-gradient-to-r from-[#f4ddbe] to-[#825f3d] bg-clip-text px-4 text-center text-[15vw] font-semibold uppercase leading-none text-transparent transition-all ease-linear">
              Wurzburg
            </h2>
            <div className="relative z-10 grid h-36 place-content-center rounded-t-[3rem] bg-[#120f0b] text-center">
              <p className="text-sm uppercase tracking-[0.4em] text-white/55">
                geschichte / campus / wein
              </p>
            </div>
          </footer>
        </main>
      </ReactLenis>
    );
  },
);

StickyScroll.displayName = "StickyScroll";

export default StickyScroll;
