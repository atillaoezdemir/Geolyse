import { Gallery6 } from "@/components/ui/gallery6";

const demoData = {
  heading: "Featured Projects",
  demoUrl: "/admin",
  items: [
    {
      id: "item-1",
      title: "Build Modern UIs",
      summary:
        "Create stunning user interfaces with our comprehensive design system.",
      url: "#",
      image: "/uploads/Wuerburg_Mainfestung_TourismusWuerzburg.jpg",
    },
    {
      id: "item-2",
      title: "Design System Components",
      summary:
        "Explore our library of customizable components built with shadcn/ui and Tailwind CSS.",
      url: "#",
      image: "/gallery-wuerzburg/residenz.jpg",
    },
    {
      id: "item-3",
      title: "Responsive Layouts",
      summary:
        "Build websites that look great on any device with our responsive design patterns.",
      url: "#",
      image: "/gallery-wuerzburg/alte-mainbruecke.jpg",
    },
    {
      id: "item-4",
      title: "Developer Experience",
      summary:
        "Streamline your workflow with our developer-friendly tools and documentation.",
      url: "#",
      image: "/gallery-wuerzburg/weinberg.jpg",
    },
    {
      id: "item-5",
      title: "Performance First",
      summary:
        "Create fast, optimized websites using our performance-focused components.",
      url: "#",
      image: "/gallery-wuerzburg/neue-universitaet.jpg",
    },
  ],
};

function Gallery6Demo() {
  return <Gallery6 {...demoData} />;
}

export { Gallery6Demo };
