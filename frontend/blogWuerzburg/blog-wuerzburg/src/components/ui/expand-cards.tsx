"use client";

import { useState } from "react";
import Image from "next/image";

const images = [
  {
    src: "/uploads/Wuerburg_Mainfestung_TourismusWuerzburg.jpg",
    alt: "Main und Festung Marienberg",
  },
  {
    src: "/gallery-wuerzburg/festung-main.jpg",
    alt: "Festung Marienberg am Mainufer",
  },
  {
    src: "/gallery-wuerzburg/alte-mainbruecke.jpg",
    alt: "Alte Mainbruecke",
  },
  {
    src: "/gallery-wuerzburg/residenz.jpg",
    alt: "Wuerzburger Residenz",
  },
  {
    src: "/gallery-wuerzburg/neue-universitaet.jpg",
    alt: "Neue Universitaet Wuerzburg",
  },
  {
    src: "/gallery-wuerzburg/alte-universitaet.jpg",
    alt: "Alte Universitaet",
  },
  {
    src: "/gallery-wuerzburg/dom.jpg",
    alt: "St.-Kilians-Dom",
  },
  {
    src: "/gallery-wuerzburg/tram.jpg",
    alt: "Strassenbahn am Dom",
  },
  {
    src: "/gallery-wuerzburg/weinberg.jpg",
    alt: "Wuerzburger Weinberg",
  },
  {
    src: "/gallery-wuerzburg/main-panorama.jpg",
    alt: "Panorama der Altstadt",
  },
];

const ExpandOnHover = () => {
  const [expandedImage, setExpandedImage] = useState(3);

  const getImageWidth = (index: number) =>
    index === expandedImage ? "24rem" : "5rem";

  return (
    <div className="w-full bg-[#f5f1ea] py-10 md:py-14">
      <div className="mx-auto w-full max-w-7xl px-4 md:px-6">
        <div className="mb-8 flex items-end justify-between gap-6">
          <div>
            <p className="text-xs uppercase tracking-[0.35em] text-[#9c6b37]">
              Erweiterte Galerie
            </p>
            <h2 className="mt-3 font-serif text-3xl leading-tight text-[#241912] md:text-5xl">
              Wuerzburg in verdichteten Bildstreifen
            </h2>
          </div>
          <p className="hidden max-w-sm text-sm leading-7 text-[#6b5543] lg:block">
            Fahre ueber die Karten und oeffne einzelne Motive aus Festung,
            Residenz, Main, Weinberg und Universitaetsleben.
          </p>
        </div>

        <div className="overflow-hidden rounded-[2rem] border border-[#e2cfb3] bg-white/80 p-3 shadow-[0_26px_70px_-38px_rgba(44,24,10,0.28)] backdrop-blur-xl md:p-4">
          <div className="hidden w-full items-center justify-center gap-1 lg:flex">
            {images.map((image, idx) => (
              <button
                key={image.src}
                type="button"
                className="relative shrink-0 overflow-hidden rounded-[1.6rem] transition-all duration-500 ease-in-out outline-none focus-visible:ring-2 focus-visible:ring-[#9c6b37]/40"
                style={{
                  width: getImageWidth(idx + 1),
                  height: "28rem",
                }}
                onMouseEnter={() => setExpandedImage(idx + 1)}
                onFocus={() => setExpandedImage(idx + 1)}
                onClick={() => setExpandedImage(idx + 1)}
                aria-label={image.alt}
                aria-pressed={expandedImage === idx + 1}
              >
                <Image
                  className="object-cover"
                  src={image.src}
                  alt={image.alt}
                  fill
                  sizes="(max-width: 1024px) 100vw, 25vw"
                />
                <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/55 to-transparent px-4 pb-4 pt-10 text-left text-sm font-medium text-white">
                  {image.alt}
                </div>
              </button>
            ))}
          </div>

          <div className="grid gap-3 lg:hidden sm:grid-cols-2">
            {images.map((image) => (
              <button
                key={image.src}
                type="button"
                className="relative overflow-hidden rounded-[1.6rem] border border-[#eadcc9] text-left outline-none focus-visible:ring-2 focus-visible:ring-[#9c6b37]/40"
                onClick={() => setExpandedImage(images.findIndex(({ src }) => src === image.src) + 1)}
              >
                <div className="relative h-64 w-full">
                  <Image
                    className="object-cover"
                    src={image.src}
                    alt={image.alt}
                    fill
                    sizes="(max-width: 1024px) 100vw, 50vw"
                  />
                </div>
                <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/55 to-transparent px-4 pb-4 pt-10 text-left text-sm font-medium text-white">
                  {image.alt}
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExpandOnHover;
