import type { NextConfig } from "next";
import createNextIntlPlugin from 'next-intl/plugin';

const withNextIntl = createNextIntlPlugin();
const projectRoot = process.cwd();

const nextConfig: NextConfig = {
  outputFileTracingRoot: projectRoot,
  transpilePackages: ["react-markdown", "remark-gfm"],
  turbopack: {
    root: projectRoot,
  },
};

export default withNextIntl(nextConfig);
