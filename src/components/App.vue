<script>
import { newParagraph, storeParagraphs } from "../utils/paragraph";
import { applyDrag } from "../utils/applyDrag";
import ViewDialogue from "./ViewDialogue.vue";
import ViewParagraph from "./ViewParagraph.vue";

export default {
  components: { ViewDialogue, ViewParagraph },

  props: ["initialParagraphs"],

  data() {
    return {
      characters: {},

      /** @type {import("../paragraph").Paragraph[]} */
      paragraphs: this.initialParagraphs.map(obj =>
        newParagraph(obj.kind, obj.text, obj.characterSpeaking, obj.image)
      ),
      
      /** @type {number | null} */
      currentItem: null,
    }
  },

  watch: {
    // Monitor changes in the paragraphs array and save to localStorage
    paragraphs: storeParagraphs,
  },
    
  created() {
    this.doFetchCharacters().then(data => {
      this.characters = data;
    });
  },

  methods: {
    doCreateItem(index, type='dialogue') {
      const nextItems = this.paragraphs.slice();
      index = isNaN(index) ? nextItems.length : index;
      nextItems.splice(index, 0, newParagraph(type));
      this.paragraphs = nextItems;
    },

    doUpdateItem(index, property, value) {
      const nextItem = {...this.paragraphs[index], [property]: value};
      const nextItems = this.paragraphs.slice();
      nextItems.splice(index, 1, nextItem);
      this.paragraphs = nextItems;
    },

    doRemoveItem(index) {
      const proceed = window.confirm("Do you want to delete this paragraph? There's no undo.");
      if (proceed) {
        const nextItems = this.paragraphs.slice();
        nextItems.splice(index, 1);
        this.paragraphs = nextItems;
      }
    },

    doSelectItem(index) {
      this.currentItem = index;
    },

    doClearItems() {
      const proceed = window.confirm("Do you want to delete all the dialogue? There's no undo.");
      if (proceed) {
        this.paragraphs = [newParagraph('dialogue')];
      }
    },

    doFetchCharacters() {
      return window.fetch('/characters.json')
        .then(response => response.json())
    },

    doFetchSprites(character) {
      return window.fetch(`/characters/${character}.json`)
        .then(response => response.json())
    },

    doDrop(dropResult) {
      this.paragraphs = applyDrag(this.paragraphs, dropResult);
    },

    doExportToCSV() {
      let csvContent = "Int (1),Int (2),String (3),String (4),String (5),String (6),String (7),String (8),String (9),String (10),String (11),String (12)\n";
      csvContent += this.paragraphs.map((p, index) => {
        const character = p.characterSpeaking.trim() === "" ? "305" : p.    characterSpeaking;
        let pic_voice = "pic_voice";
        let text = ""
        if (character == "305") {
          text += "{fc(57e4f1)";
        }
        text += p.text.replace(/,/g, ' ');
        if (character == "305") {
          text += "}";
          pic_voice = "";
        }
        return `${(index + 1) * 10},${character},${text},pic_voice,${text}`; // Add index + 1 as the first column
      }).join('\n');
    
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.setAttribute('download', 'dialogue.csv');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },
  },
}
</script>

<template>
  <ViewDialogue v-if="currentItem === null"
    :items="paragraphs"
  />
  <ViewParagraph v-else
    :index="currentItem"
  />
</template>
