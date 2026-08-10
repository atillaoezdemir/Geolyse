"use client";

import { useEffect } from "react";
import { useParams, useRouter } from "next/navigation";

export default function ProjectPage() {
  const params = useParams();
  const router = useRouter();
  const id = params.id;
  const locale = params.locale;

  useEffect(() => {
    router.replace(`/${locale}/projects/${id}/overview`);
  }, [id, locale, router]);

  return null;
}
