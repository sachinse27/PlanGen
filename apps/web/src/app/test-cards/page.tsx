'use client';

import { useState } from 'react';
import EnhancedCardPreview from '../../components/EnhancedCardPreview';
import { Card } from '../../types';

export default function TestCardsPage() {
  const dummyCards: Card[] = [
    {
      front: "What is the mitochondria?",
      back: "The mitochondria is known as the powerhouse of the cell, responsible for producing ATP through cellular respiration.",
      tags: ["Biology", "Cell Biology"],
      hierarchicalTags: ["Biology::Cell Biology::Organelles"],
      type: "cloze",
      fillInTheBlank: {
        question: "The {{c1::mitochondria}} is the powerhouse of the cell.",
        blanks: ["mitochondria"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=cellular-biology-intro"],
        educationalLinks: ["https://www.khanacademy.org/science/biology", "https://www.coursera.org/learn/cell-biology"],
        documentReferences: [],
        suggestedSearches: ["mitochondria function tutorial", "cellular respiration explanation"]
      }
    },
    {
      front: "What is photosynthesis?",
      back: "Photosynthesis is the process by which plants convert light energy, carbon dioxide, and water into glucose and oxygen.",
      tags: ["Biology", "Plant Biology"],
      hierarchicalTags: ["Biology::Plant Biology::Photosynthesis"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Photosynthesis}} converts light energy into chemical energy.",
        blanks: ["Photosynthesis"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=photosynthesis-explained"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/photosynthesis", "https://mit.edu/biology/photosynthesis"],
        documentReferences: ["Plant Biology Textbook Chapter 8"],
        suggestedSearches: ["photosynthesis process tutorial", "chloroplast function guide"]
      }
    },
    {
      front: "What is DNA?",
      back: "DNA (Deoxyribonucleic acid) is the hereditary material that contains genetic instructions for the development and function of living organisms.",
      tags: ["Biology", "Genetics"],
      hierarchicalTags: ["Biology::Genetics::DNA"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::DNA}} contains the genetic instructions for life.",
        blanks: ["DNA"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=dna-structure"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/dna", "https://www.coursera.org/learn/genetics"],
        documentReferences: [],
        suggestedSearches: ["DNA structure tutorial", "genetic code explanation"]
      }
    },
    {
      front: "What is the difference between prokaryotes and eukaryotes?",
      back: "Prokaryotes lack a membrane-bound nucleus and organelles, while eukaryotes have a nucleus enclosed by a nuclear membrane and contain various organelles.",
      tags: ["Biology", "Cell Biology"],
      hierarchicalTags: ["Biology::Cell Biology::Cell Types"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Prokaryotes}} lack a membrane-bound nucleus, while {{c2::eukaryotes}} have one.",
        blanks: ["Prokaryotes", "eukaryotes"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=prokaryote-eukaryote"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/cell-types"],
        documentReferences: [],
        suggestedSearches: ["prokaryote vs eukaryote comparison", "cell types biology"]
      }
    },
    {
      front: "What is enzyme catalysis?",
      back: "Enzyme catalysis is the process by which enzymes accelerate biochemical reactions by lowering the activation energy required for the reaction to occur.",
      tags: ["Biology", "Biochemistry"],
      hierarchicalTags: ["Biology::Biochemistry::Enzymes"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Enzymes}} lower the {{c2::activation energy}} of reactions.",
        blanks: ["Enzymes", "activation energy"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=enzyme-function"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/enzymes", "https://mit.edu/biology/enzyme-kinetics"],
        documentReferences: ["Biochemistry Textbook Chapter 12"],
        suggestedSearches: ["enzyme catalysis mechanism", "activation energy biology"]
      }
    },
    {
      front: "What is natural selection?",
      back: "Natural selection is the process by which organisms with favorable traits are more likely to survive and reproduce, leading to evolutionary change over time.",
      tags: ["Biology", "Evolution"],
      hierarchicalTags: ["Biology::Evolution::Natural Selection"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Natural selection}} leads to evolutionary change over time.",
        blanks: ["Natural selection"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=natural-selection-darwin"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/evolution"],
        documentReferences: [],
        suggestedSearches: ["Darwin evolution theory", "natural selection examples"]
      }
    },
    {
      front: "What is the structure of an atom?",
      back: "An atom consists of a nucleus containing protons and neutrons, surrounded by electrons in energy levels or shells.",
      tags: ["Chemistry", "Atomic Structure"],
      hierarchicalTags: ["Chemistry::Atomic Structure::Basic Structure"],
      type: "cloze",
      fillInTheBlank: {
        question: "An atom has a {{c1::nucleus}} surrounded by {{c2::electrons}}.",
        blanks: ["nucleus", "electrons"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=atomic-structure"],
        educationalLinks: ["https://www.khanacademy.org/science/chemistry/atomic-structure"],
        documentReferences: [],
        suggestedSearches: ["atomic structure chemistry", "electron shell model"]
      }
    },
    {
      front: "What is photosynthesis equation?",
      back: "The equation for photosynthesis is: 6CO₂ + 6H₂O + light energy → C₆H₁₂O₆ + 6O₂",
      tags: ["Biology", "Chemistry"],
      hierarchicalTags: ["Biology::Plant Biology::Photosynthesis Equation"],
      type: "cloze",
      fillInTheBlank: {
        question: "Photosynthesis: {{c1::6CO₂ + 6H₂O}} + light → {{c2::C₆H₁₂O₆ + 6O₂}}",
        blanks: ["6CO₂ + 6H₂O", "C₆H₁₂O₆ + 6O₂"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=photosynthesis-equation"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/photosynthesis-equation"],
        documentReferences: [],
        suggestedSearches: ["photosynthesis chemical equation", "glucose oxygen production"]
      }
    },
    {
      front: "What is cellular respiration?",
      back: "Cellular respiration is the process by which cells break down glucose and other organic molecules to release energy in the form of ATP.",
      tags: ["Biology", "Cell Biology"],
      hierarchicalTags: ["Biology::Cell Biology::Cellular Respiration"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Cellular respiration}} breaks down glucose to produce {{c2::ATP}}.",
        blanks: ["Cellular respiration", "ATP"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=cellular-respiration"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/cellular-respiration", "https://www.coursera.org/learn/cell-energy"],
        documentReferences: [],
        suggestedSearches: ["cellular respiration process", "ATP production biology"]
      }
    },
    {
      front: "What is protein synthesis?",
      back: "Protein synthesis is the process by which cells build proteins using genetic information from DNA, involving transcription and translation.",
      tags: ["Biology", "Molecular Biology"],
      hierarchicalTags: ["Biology::Molecular Biology::Protein Synthesis"],
      type: "cloze",
      fillInTheBlank: {
        question: "Protein synthesis involves {{c1::transcription}} and {{c2::translation}}.",
        blanks: ["transcription", "translation"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=protein-synthesis"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/gene-expression"],
        documentReferences: ["Molecular Biology Textbook Chapter 15"],
        suggestedSearches: ["transcription translation process", "mRNA protein synthesis"]
      }
    },
    {
      front: "What is osmosis?",
      back: "Osmosis is the movement of water molecules across a semipermeable membrane from an area of lower solute concentration to higher solute concentration.",
      tags: ["Biology", "Cell Biology"],
      hierarchicalTags: ["Biology::Cell Biology::Transport Mechanisms"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Osmosis}} is the movement of {{c2::water}} across membranes.",
        blanks: ["Osmosis", "water"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=osmosis-diffusion"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/membranes-transport"],
        documentReferences: [],
        suggestedSearches: ["osmosis diffusion difference", "cell membrane transport"]
      }
    },
    {
      front: "What is the periodic table?",
      back: "The periodic table is a tabular arrangement of chemical elements organized by atomic number, electron configuration, and recurring chemical properties.",
      tags: ["Chemistry", "Elements"],
      hierarchicalTags: ["Chemistry::Elements::Periodic Table"],
      type: "cloze",
      fillInTheBlank: {
        question: "The {{c1::periodic table}} organizes elements by {{c2::atomic number}}.",
        blanks: ["periodic table", "atomic number"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=periodic-table-explained"],
        educationalLinks: ["https://www.khanacademy.org/science/chemistry/periodic-table"],
        documentReferences: [],
        suggestedSearches: ["periodic table trends", "chemical elements properties"]
      }
    },
    {
      front: "What is Newton's first law?",
      back: "Newton's first law states that an object at rest stays at rest, and an object in motion stays in motion with the same speed and in the same direction, unless acted upon by an unbalanced force.",
      tags: ["Physics", "Mechanics"],
      hierarchicalTags: ["Physics::Classical Mechanics::Newton's Laws"],
      type: "cloze",
      fillInTheBlank: {
        question: "Newton's first law is also called the law of {{c1::inertia}}.",
        blanks: ["inertia"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=newtons-laws"],
        educationalLinks: ["https://www.khanacademy.org/science/physics/forces-newtons-laws"],
        documentReferences: [],
        suggestedSearches: ["Newton's laws physics", "inertia examples"]
      }
    },
    {
      front: "What is evolution?",
      back: "Evolution is the process by which different kinds of living organisms develop and diversify from earlier forms through natural selection and genetic variation.",
      tags: ["Biology", "Evolution"],
      hierarchicalTags: ["Biology::Evolution::Theory"],
      type: "cloze",
      fillInTheBlank: {
        question: "{{c1::Evolution}} occurs through {{c2::natural selection}} and genetic variation.",
        blanks: ["Evolution", "natural selection"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=evolution-explained"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/evolution-natural-selection", "https://mit.edu/biology/evolution"],
        documentReferences: ["Origin of Species by Darwin"],
        suggestedSearches: ["evolution theory biology", "natural selection examples"]
      }
    },
    {
      front: "What is the water cycle?",
      back: "The water cycle is the continuous movement of water on, above, and below the Earth's surface through processes like evaporation, condensation, and precipitation.",
      tags: ["Earth Science", "Environment"],
      hierarchicalTags: ["Earth Science::Hydrology::Water Cycle"],
      type: "cloze",
      fillInTheBlank: {
        question: "The water cycle includes {{c1::evaporation}}, {{c2::condensation}}, and {{c3::precipitation}}.",
        blanks: ["evaporation", "condensation", "precipitation"]
      },
      references: {
        videoLinks: ["https://www.youtube.com/watch?v=water-cycle"],
        educationalLinks: ["https://www.khanacademy.org/science/biology/ecology/water-cycle"],
        documentReferences: [],
        suggestedSearches: ["water cycle process", "evaporation condensation precipitation"]
      }
    }
  ];

  return (
    <div>
      <EnhancedCardPreview
        cards={dummyCards}
        totalCardCount={dummyCards.length}
        deckTitle="Test Biology & Science Deck"
      />
    </div>
  );
}