"use client";

import Image from "next/image";
import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Carousel,
  CarouselApi,
  CarouselContent,
  CarouselItem,
} from "@/components/ui/carousel";

export interface Gallery4Item {
  id: string;
  title: string;
  description: string;
  href: string;
  image: string;
}

export interface Gallery4Props {
  title?: string;
  description?: string;
  items: Gallery4Item[];
}

const Gallery4 = ({
  title = "Case Studies",
  description = "Kuratiert, lesbar und direkt mit den vollstaendigen Inhalten verbunden.",
  items,
}: Gallery4Props) => {
  const [carouselApi, setCarouselApi] = useState<CarouselApi>();
  const [canScrollPrev, setCanScrollPrev] = useState(false);
  const [canScrollNext, setCanScrollNext] = useState(false);
  const [currentSlide, setCurrentSlide] = useState(0);

  useEffect(() => {
    if (!carouselApi) {
      return;
    }

    const updateSelection = () => {
      setCanScrollPrev(carouselApi.canScrollPrev());
      setCanScrollNext(carouselApi.canScrollNext());
      setCurrentSlide(carouselApi.selectedScrollSnap());
    };

    const frame = requestAnimationFrame(updateSelection);
    carouselApi.on("select", updateSelection);
    carouselApi.on("reInit", updateSelection);

    return () => {
      cancelAnimationFrame(frame);
      carouselApi.off("select", updateSelection);
      carouselApi.off("reInit", updateSelection);
    };
  }, [carouselApi]);

  return (
    <section className="py-20 md:py-24">
      <div className="mx-auto max-w-7xl px-4 md:px-6">
        <div className="mb-8 flex items-end justify-between md:mb-14 lg:mb-16">
          <div className="flex flex-col gap-4">
            <h2 className="font-serif text-3xl font-medium text-[#241912] md:text-4xl lg:text-5xl">
              {title}
            </h2>
            <p className="max-w-2xl text-base leading-8 text-[#6b5543]">
              {description}
            </p>
          </div>
          <div className="hidden shrink-0 gap-2 md:flex">
            <Button
              size="icon"
              variant="ghost"
              onClick={() => carouselApi?.scrollPrev()}
              disabled={!canScrollPrev}
              className="size-11 rounded-full border border-[#ddc6a5] bg-white/78 text-[#6d4e35] shadow-[0_14px_34px_-22px_rgba(44,24,10,0.25)] disabled:pointer-events-auto"
            >
              <ArrowLeft className="size-5" />
            </Button>
            <Button
              size="icon"
              variant="ghost"
              onClick={() => carouselApi?.scrollNext()}
              disabled={!canScrollNext}
              className="size-11 rounded-full border border-[#ddc6a5] bg-white/78 text-[#6d4e35] shadow-[0_14px_34px_-22px_rgba(44,24,10,0.25)] disabled:pointer-events-auto"
            >
              <ArrowRight className="size-5" />
            </Button>
          </div>
        </div>
      </div>
      <div className="w-full">
        <Carousel
          setApi={setCarouselApi}
          opts={{
            align: "start",
            containScroll: "trimSnaps",
            skipSnaps: false,
            breakpoints: {
              "(max-width: 768px)": {
                dragFree: true,
              },
            },
          }}
        >
          <CarouselContent className="ml-4 mr-4 md:ml-6 md:mr-6 2xl:ml-[max(2rem,calc(50vw-760px))] 2xl:mr-[max(2rem,calc(50vw-760px))]">
            {items.map((item) => (
              <CarouselItem
                key={item.id}
                className="basis-[88%] sm:basis-[70%] md:basis-[52%] lg:basis-1/3"
              >
                <Link href={item.href} className="group block rounded-xl">
                  <div className="group relative h-full min-h-[31rem] max-w-full overflow-hidden rounded-[1.7rem] border border-[#e2c8a5]/70 bg-white shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)] md:min-h-[33rem]">
                    <div className="absolute inset-0">
                      <Image
                        src={item.image}
                        alt={item.title}
                        fill
                        sizes="(max-width: 640px) 88vw, (max-width: 1024px) 52vw, 33vw"
                        className="object-cover object-center transition-transform duration-300 group-hover:scale-105"
                      />
                    </div>
                    <div className="absolute inset-0 h-full bg-[linear-gradient(rgba(29,20,13,0.04),rgba(29,20,13,0.28),rgba(29,20,13,0.88)_100%)]" />
                    <div className="absolute inset-x-0 bottom-0 flex flex-col items-start p-6 text-[#f8efe2] md:p-8">
                      <div className="mb-2 pt-4 font-serif text-2xl font-semibold leading-tight md:mb-3 lg:pt-4">
                        {item.title}
                      </div>
                      <div className="mb-8 line-clamp-4 text-sm leading-7 text-[#f2e3cf] md:mb-12 md:text-base lg:mb-9">
                        {item.description}
                      </div>
                      <div className="flex items-center text-sm font-medium uppercase tracking-[0.24em]">
                        Direkt lesen
                        <ArrowRight className="ml-2 size-5 transition-transform group-hover:translate-x-1" />
                      </div>
                    </div>
                  </div>
                </Link>
              </CarouselItem>
            ))}
          </CarouselContent>
        </Carousel>
        <div className="mt-8 flex justify-center gap-2">
          {items.map((_, index) => (
            <button
              key={index}
              className={`h-2.5 w-2.5 rounded-full transition-colors ${
                currentSlide === index ? "bg-[#1d140d]" : "bg-[#1d140d]/18"
              }`}
              onClick={() => carouselApi?.scrollTo(index)}
              aria-label={`Go to slide ${index + 1}`}
            />
          ))}
        </div>
      </div>
    </section>
  );
};

export { Gallery4 };
