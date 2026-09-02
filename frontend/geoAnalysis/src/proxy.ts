import createMiddleware from 'next-intl/middleware';

export default createMiddleware({
  // A list of all locales that are supported
  locales: ['de', 'en'],

  // Used when no locale matches
  defaultLocale: 'de',
  
  // Optional: prevent the default locale from appearing in the URL
  localePrefix: 'always' 
});

export const config = {
  // Ignore Next internals and every static asset (for example /brand/thws-logo.png).
  matcher: '/((?!api|_next|.*\\..*).*)'
};
