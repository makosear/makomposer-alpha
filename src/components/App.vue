<script>
import { newParagraph, storeParagraphs } from "../utils/paragraph";
import { applyDrag } from "../utils/applyDrag";
import ViewDialogue from "./ViewDialogue.vue";
import ViewParagraph from "./ViewParagraph.vue";
import JSZip from "jszip"; 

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

    async doFetchSprites(character) {
      // Try /characters/ first
      let response = await window.fetch(`/characters/${character}.json`);
      if (response.ok) {
        return response.json();
      }
      // Try /thl-characters/ next
      response = await window.fetch(`/thl-characters/${character}.json`);
      console.log("found thl-characters for", character);
      if (response.ok) {
        return response.json();
      }
      // If neither exists, throw a clear error
      throw new Error(`Failed to fetch sprites for character: ${character}`);
    },

    doDrop(dropResult) {
      this.paragraphs = applyDrag(this.paragraphs, dropResult);
    },

    doExportToCSV() {
      let csvContent = "Int (1),Int (2),String (3),String (4),String (5),String (6),String (7),String (8),String (9),String (10),String (11),String (12)\n";
      csvContent += this.paragraphs.map((p, index) => {
        const character = p.characterSpeaking.trim() === "" ? "305" : p.characterSpeaking;
        let pic_voice = "pic_voice";
        let text = "";
        if (character === "305") {
          text += "{fc(57e4f1)";
        }
        text += p.text.replace(/,/g, ' ');
        if (character === "305") {
          text += "}";
          pic_voice = "";
        }
        return `${(index + 1) * 10},${character},${text},${pic_voice},${text}`; 
      }).join('\n');

      const fileName = "s11_b_queerkumi_a0_d035_m010_010";

      let luaContent = "";
      luaContent += `require(\"include\")\nfunction ${fileName}()\n`;
      luaContent += `\tField_Talk_Start(\"${fileName}\")\n`;

      /*
        for each p. 
        you add 
          //gimmick being those little reactions sprites can have
          if (isGimmick) += CameraMoveChrManualSetEnv(${character}, EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          else += CameraMoveChrAutoSetEnv(EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          ChangeChrPicture(${character}, ${image})
          if (isGimmick) += EventCharacter{gimmick}(${character})
          Message(${index})

        these should be the default but THERE SHOULD WAYS TO HAVE THE FOLLOWING COMMANDS
        something like if p.text.startsWith("@")
            and then a switchCase for @bgm TALK_TALK
            @start_default_camera 
            @fade field
            @fade black
        += PlayEventBGM(${bgmId})
        cameraType1 = "com01_railcam"
        cameraType2 = "followCam_loc_01_01"
        += Field.SetTalkCamera("${cameraType1}, ${cameraType2}")
        += StartTalkCamera(true)
        += FadeIfNeeded(EVENT_KINDS_FIELD)

        if (isBGMPlaying) += StopBGM(1)
        += MessageClose()
        += FadeIfNeeded(EVENT_KINDS_BLACK)

        AND we have stuff if takumi is talking:

        OpenWipe(1, EVENT_WIPE_CAMERA_DEFAULT)
        Window.ChangeWipeEqualizer(true)
        CloseWipe()
          
      */
      luaContent += `\tField_Talk_End(1)\nend\nfunction main()\n\t${fileName}()\nend`;

    
      const zip = new JSZip();
  
      

      zip.file(`${fileName}.csv`, csvContent);
    
      zip.file(`${fileName}.lua`, luaContent);
    
      zip.generateAsync({ type: "blob" }).then((blob) => {
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.setAttribute("download", `${fileName}.zip`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      });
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
