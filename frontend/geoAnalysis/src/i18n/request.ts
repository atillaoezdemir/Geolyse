import {getRequestConfig} from 'next-intl/server';

export default getRequestConfig(async ({requestLocale}) => {
  // Provide a static locale, fetch a user setting, 
  // read from `cookies()`, `headers()`, etc.
  const locale = (await requestLocale) ?? "de";

  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default
  };
});
