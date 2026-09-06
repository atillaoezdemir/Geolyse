import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "./accordion";

describe("Accordion", () => {
  afterEach(cleanup);

  it("renders collapsed by default in single mode", () => {
    render(
      <Accordion type="single">
        <AccordionItem value="item-1">
          <AccordionTrigger value="item-1">Trigger 1</AccordionTrigger>
          <AccordionContent value="item-1">Content 1</AccordionContent>
        </AccordionItem>
      </Accordion>,
    );

    const trigger = screen.getByRole("button", { name: /Trigger 1/i });
    expect(trigger.getAttribute("aria-expanded")).toBe("false");
    expect(screen.queryByText("Content 1")).toBeNull();
  });

  it("toggles item expansion on click", async () => {
    const user = userEvent.setup();
    render(
      <Accordion type="single">
        <AccordionItem value="item-1">
          <AccordionTrigger value="item-1">Trigger 1</AccordionTrigger>
          <AccordionContent value="item-1">Content 1</AccordionContent>
        </AccordionItem>
      </Accordion>,
    );

    const trigger = screen.getByRole("button", { name: /Trigger 1/i });
    await user.click(trigger);
    expect(trigger.getAttribute("aria-expanded")).toBe("true");
    expect(screen.getByText("Content 1")).toBeDefined();

    await user.click(trigger);
    expect(trigger.getAttribute("aria-expanded")).toBe("false");
    expect(screen.queryByText("Content 1")).toBeNull();
  });

  it("allows multiple items open in multiple mode", async () => {
    const user = userEvent.setup();
    render(
      <Accordion type="multiple">
        <AccordionItem value="item-1">
          <AccordionTrigger value="item-1">Trigger 1</AccordionTrigger>
          <AccordionContent value="item-1">Content 1</AccordionContent>
        </AccordionItem>
        <AccordionItem value="item-2">
          <AccordionTrigger value="item-2">Trigger 2</AccordionTrigger>
          <AccordionContent value="item-2">Content 2</AccordionContent>
        </AccordionItem>
      </Accordion>,
    );

    await user.click(screen.getByRole("button", { name: /Trigger 1/i }));
    await user.click(screen.getByRole("button", { name: /Trigger 2/i }));

    expect(screen.getByText("Content 1")).toBeDefined();
    expect(screen.getByText("Content 2")).toBeDefined();
  });
});
