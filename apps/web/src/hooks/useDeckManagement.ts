import { useState } from 'react';
import { GeneratedDeck } from '../types';
import { deckApi } from '../lib/api';
import { DOWNLOAD_DELAY_MS, MESSAGES } from '../lib/constants';

export function useDeckManagement() {
  const [decks, setDecks] = useState<GeneratedDeck[]>([]);

  const addDeck = (deck: GeneratedDeck) => {
    setDecks(prev => [...prev, deck]);
  };

  const removeDeck = (deckId: string) => {
    setDecks(prev => prev.filter(deck => deck.id !== deckId));
  };

  const toggleDeckSelection = (deckId: string) => {
    setDecks(prev => prev.map(deck => 
      deck.id === deckId ? { ...deck, selected: !deck.selected } : deck
    ));
  };

  const togglePreview = (deckId: string) => {
    setDecks(prev => prev.map(deck => 
      deck.id === deckId ? { ...deck, showPreview: !deck.showPreview } : deck
    ));
  };

  const selectAllDecks = (selected: boolean) => {
    setDecks(prev => prev.map(deck => ({ ...deck, selected })));
  };

  const downloadDeck = async (deckId: string, deckTitle: string) => {
    try {
      await deckApi.download(deckId, deckTitle);
    } catch (error) {
      console.error('Failed to download deck:', error);
      alert(MESSAGES.DOWNLOAD_ERROR);
    }
  };

  const downloadSelectedDecks = async () => {
    const selectedDecks = decks.filter(deck => deck.selected);
    
    for (const deck of selectedDecks) {
      try {
        await deckApi.download(deck.id, deck.title);
        // Small delay between downloads
        await new Promise(resolve => setTimeout(resolve, DOWNLOAD_DELAY_MS));
      } catch (error) {
        console.error(`Failed to download deck ${deck.title}:`, error);
      }
    }
  };

  const selectedCount = decks.filter(deck => deck.selected).length;

  return {
    decks,
    addDeck,
    removeDeck,
    toggleDeckSelection,
    togglePreview,
    selectAllDecks,
    downloadDeck,
    downloadSelectedDecks,
    selectedCount
  };
}