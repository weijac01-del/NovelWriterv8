import '@testing-library/jest-dom/vitest';
import { afterEach, vi } from 'vitest';

class MockEventSource {
  url: string;
  onerror: ((this: EventSource, ev: Event) => unknown) | null = null;
  private listeners: Record<string, Array<(event: MessageEvent) => void>> = {};

  constructor(url: string) {
    this.url = url;
  }

  addEventListener(type: string, listener: (event: MessageEvent) => void) {
    this.listeners[type] = [...(this.listeners[type] ?? []), listener];
  }

  removeEventListener(type: string, listener: (event: MessageEvent) => void) {
    this.listeners[type] = (this.listeners[type] ?? []).filter((candidate) => candidate !== listener);
  }

  dispatch(type: string, data: string) {
    const event = new MessageEvent(type, { data });
    (this.listeners[type] ?? []).forEach((listener) => listener(event));
  }

  close() {}
}

class ResizeObserverNoop {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}

if (typeof globalThis.EventSource === 'undefined') {
  Object.defineProperty(globalThis, 'EventSource', {
    value: MockEventSource,
    writable: true,
  });
}

if (typeof globalThis.ResizeObserver === 'undefined') {
  Object.defineProperty(globalThis, 'ResizeObserver', {
    value: ResizeObserverNoop,
    writable: true,
  });
}

if (typeof document.elementFromPoint !== 'function') {
  Object.defineProperty(document, 'elementFromPoint', {
    value: () => document.activeElement ?? document.body,
    writable: true,
  });
}

afterEach(() => {
  vi.restoreAllMocks();
});
