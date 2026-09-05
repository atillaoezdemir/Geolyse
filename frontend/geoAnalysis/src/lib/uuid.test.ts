import { afterEach, describe, expect, it, vi } from "vitest";

import { createUuid } from "@/lib/uuid";

const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("createUuid", () => {
  it("uses the native randomUUID implementation when available", () => {
    const randomUUID = vi.fn(() => "native-uuid");
    vi.stubGlobal("crypto", { randomUUID });

    expect(createUuid()).toBe("native-uuid");
    expect(randomUUID).toHaveBeenCalledOnce();
  });

  it("creates a canonical RFC 4122 v4 UUID from getRandomValues when randomUUID is unavailable", () => {
    let seed = 0;
    vi.stubGlobal("crypto", {
      getRandomValues: (bytes: Uint8Array) => {
        for (let index = 0; index < bytes.length; index += 1) {
          bytes[index] = seed + index;
        }
        seed += 16;
        return bytes;
      },
    });

    const first = createUuid();
    const second = createUuid();

    expect(first).toMatch(UUID_V4);
    expect(second).toMatch(UUID_V4);
    expect(first[14]).toBe("4");
    expect(first[19]).toMatch(/[89ab]/i);
    expect(first).not.toBe(second);
  });

  it("does not depend on window during SSR-style execution", () => {
    vi.stubGlobal("window", undefined);
    vi.stubGlobal("crypto", { randomUUID: () => "server-uuid" });

    expect(createUuid()).toBe("server-uuid");
  });

  it("fails clearly when no cryptographically secure random source is available", () => {
    vi.stubGlobal("crypto", undefined);

    expect(() => createUuid()).toThrow("cryptographically secure random source");
  });
});
