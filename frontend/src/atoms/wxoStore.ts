// wxoStore.ts
import { atom } from "jotai";

export const hideWxoAtom = atom<boolean>(true);

// TODO how to make the following work..?
export const wxoInitializedAtom = atom<boolean>(false);
// store the web chat instance (whatever the loader returns)
export const wxoInstanceAtom = atom<any | null>(null);
