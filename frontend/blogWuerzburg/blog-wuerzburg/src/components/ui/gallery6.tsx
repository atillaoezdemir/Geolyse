"use client";

import Image from "next/image";
import Link from "next/link";
import { ArrowLeft, ArrowRight, ArrowUpRight } from "lucide-react";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import {
  Carousel,
  CarouselApi,
  CarouselContent,
  CarouselItem,
} from "@/components/ui/carousel";

interface GalleryItem {
  id: string;
  title: string;
  summary: string;
  url: string;
  image: string;
}

interface Gallery6Props {
  heading?: string;
  demoUrl?: string;
  items?: GalleryItem[];
}

const Gallery6 = ({
  heading = "Gallery",
  demoUrl = "/admin",
  items = [],
}: Gallery6Props) => {
  const [carouselApi, setCarouselApi] = useState<CarouselApi>();
  const [canScrollPrev, setCanScrollPrev] = useState(false);
  const [canScrollNext, setCanScrollNext] = useState(false);

  useEffect(() => {
    if (!carouselApi) {
      return;
    }
    const updateSelection = () => {
      setCanScrollPrev(carouselApi.canScrollPrev());
      setCanScrollNext(carouselApi.canScrollNext());
    };
    updateSelection();
    carouselApi.on("select", updateSelection);
    return () => {
      carouselApi.off("select", updateSelection);
    };
  }, [carouselApi]);

  return (
    <section className="py-20 md:py-24">
      <div className="mx-auto max-w-7xl px-4 md:px-6">
        <div className="mb-8 flex flex-col justify-between md:mb-14 md:flex-row md:items-end lg:mb-16">
          <div>
            <h2 className="mb-3 font-serif text-3xl font-semibold text-[#241912] md:mb-4 md:text-4xl lg:mb-6">
              {heading}
            </h2>
            <Link
              href={demoUrl}
              className="group flex items-center gap-1 text-sm font-medium text-[#8f6948] md:text-base lg:text-lg"
            >
              Zur Redaktion
              <ArrowUpRight className="size-4 transition-transform group-hover:translate-x-1" />
            </Link>
          </div>
          <div className="mt-8 flex shrink-0 items-center justify-start gap-2">
            <Button
              size="icon"
              variant="outline"
              onClick={() => {
                carouselApi?.scrollPrev();
              }}
              disabled={!canScrollPrev}
              className="size-11 rounded-full border-[#d9c2a1] bg-white/88 text-[#6d4e35] shadow-[0_14px_34px_-22px_rgba(44,24,10,0.35)] disabled:pointer-events-auto"
            >
              <ArrowLeft className="size-5" />
            </Button>
            <Button
              size="icon"
              variant="outline"
              onClick={() => {
                carouselApi?.scrollNext();
              }}
              disabled={!canScrollNext}
              className="size-11 rounded-full border-[#d9c2a1] bg-white/88 text-[#6d4e35] shadow-[0_14px_34px_-22px_rgba(44,24,10,0.35)] disabled:pointer-events-auto"
            >
              <ArrowRight className="size-5" />
            </Button>
          </div>
        </div>
        <div className="rounded-[2.2rem] border border-[#e5cfb0]/80 bg-white/50 p-4 shadow-[0_24px_70px_-40px_rgba(44,24,10,0.3)] backdrop-blur-sm md:p-5">
          <Carousel
            setApi={setCarouselApi}
            opts={{
              align: "start",
              skipSnaps: false,
              containScroll: "trimSnaps",
              breakpoints: {
                "(max-width: 768px)": {
                  dragFree: true,
                },
              },
            }}
            className="relative"
          >
            <CarouselContent className="ml-0 mr-0">
            {items.map((item) => (
              <CarouselItem
                key={item.id}
                className="basis-[92%] sm:basis-[72%] md:basis-1/2 lg:basis-1/3"
              >
                <Link
                  href={item.url}
                  className="group flex h-full min-h-[34rem] flex-col justify-between rounded-[1.8rem] border border-[#e2c8a5]/70 bg-white/92 p-4 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_28px_70px_-36px_rgba(44,24,10,0.45)] md:min-h-[36rem]"
                >
                  <div>
                    <div className="flex aspect-[4/3] overflow-clip rounded-[1.3rem]">
                      <div className="flex-1">
                        <div className="relative h-full w-full origin-bottom transition duration-300 group-hover:scale-105">
                          <Image
                            src={item.image}
                            alt={item.title}
                            fill
                            sizes="(max-width: 640px) 92vw, (max-width: 1024px) 50vw, 33vw"
                            className="object-cover object-center"
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="mb-2 break-words pt-5 font-serif text-2xl leading-tight text-[#241912] md:mb-3 md:text-[2rem]">
                    {item.title}
                  </div>
                  <div className="mb-8 text-base leading-8 text-[#6b5543] md:mb-10">
                    {item.summary}
                  </div>
                  <div className="flex items-center text-sm font-medium uppercase tracking-[0.24em] text-[#8f6948]">
                    Direkt lesen
                    <ArrowRight className="ml-2 size-5 transition-transform group-hover:translate-x-1" />
                  </div>
                </Link>
              </CarouselItem>
            ))}
            </CarouselContent>
          </Carousel>
        </div>
      </div>
    </section>
  );
};

export { Gallery6 };
