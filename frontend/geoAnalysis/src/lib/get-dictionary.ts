const dictionaries: Record<string, () => Promise<any>> = {
  en: () => import("@/messages/en.json").then((module) => module.default),
  tr: () => import("@/messages/tr.json").then((module) => module.default),
  de: () => import("@/messages/de.json").then((module) => module.default),
};

export const getDictionary = async (locale: string) => {
  return dictionaries[locale] ? dictionaries[locale]() : dictionaries.tr();
};
