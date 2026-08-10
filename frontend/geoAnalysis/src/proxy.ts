import createMiddleware from 'next-intl/middleware';

export default createMiddleware({
  // A list of all locales that are supported
  locales: ['en', 'tr', 'de'],

  // Used when no locale matches
  defaultLocale: 'tr',
  
  // Optional: prevent the default locale from appearing in the URL
  localePrefix: 'always' 
});

export const config = {
  // Match only internationalized pathnames
  matcher: ['/', '/(de|en|tr)/:path*', '/((?!api|_next/static|_next/image|favicon.ico).*)']
};
