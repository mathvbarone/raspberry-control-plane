import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: 'standalone',
  // NEXT_PUBLIC_* variables are automatically exposed to the browser
  // No need to explicitly set in env, but we can use it for validation
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
};

export default nextConfig;
