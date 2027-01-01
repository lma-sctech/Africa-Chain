import { describe, expect, it } from "vitest";
import { getTextDirection } from "./i18n";

describe("getTextDirection", () => {
  it("uses right-to-left layout for Arabic", () => {
    expect(getTextDirection("ar")).toBe("rtl");
  });

  it("keeps French and English left-to-right", () => {
    expect(getTextDirection("fr")).toBe("ltr");
    expect(getTextDirection("en")).toBe("ltr");
  });
});
