<script>
import Navbar from "./Navbar.vue";
import Button from "./Button.vue";
import ParagraphBlock from "./ParagraphBlock.vue";
import Select from "./Select.vue";

export default {
  components: { Navbar, Button, ParagraphBlock, Select },

  props: ["index"],

  data: function() {
    return {
      character:
        sessionStorage.getItem("composer:last_character") || 
        Object.keys(this.$root.characters)[0],
      busts: [],
      extraClass: ''
    }
  },

  computed: {
    characterList: function() {
      return Object.entries(this.$root.characters)
        .map(character => ({id: character[0], name: character[1]}))
        .sort((a, b) => a.name.localeCompare(b.name));
    },

    item() {
      return this.$root.paragraphs[this.index];
    },
    
    kind: {
      get() {
        return this.item.kind;
      },
      set(value) {
        this.$root.doUpdateItem(this.index, "kind", value);
      }
    },

    filter: {
      get() {
        const image = this.item.image;
        // if img is a url, do the following, otherwise return the direct path string
        let url;
        if (!image?.startsWith("http")) return image;

        url = image ? new URL(image) : null;
        return (url ? url.hash : null) || "#sprite";
      },
      set(value) {
        const image = this.item.image;
        if (image) {
          // if img is a url do the following
          let url = image;
          if (image?.startsWith("http")) {
            url = new URL(image);
            url.hash = value;
            this.$root.doUpdateItem(this.index, "image", url.toString());
          }

          this.$root.doUpdateItem(this.index, "image", url.toString());
        }
      }
    },

    imageClass() {
      if (!this.item.image) return '';
      if (this.item.image.startsWith('http')) {
        return 'w-32 h-24 object-cover ring-1 ring-slate-400  rounded-sm';
      }
      if (this.item.image.includes('t_pic_chr010')) {
        return 'w-32 h-24 object-cover ring-1 ring-slate-400  rounded-sm object_position_center_shoma';
      }
      // Default fallback
      return 'w-32 h-24 object-cover ring-1 ring-slate-400  rounded-sm object_position_center';
    },
  },

  watch: {
    character: function(newValue) {
      sessionStorage.setItem("composer:last_character", newValue);
      this.$root.doUpdateItem(this.index, 'characterSpeaking', newValue);
      this.busts = [];
      this.$root.doFetchSprites(newValue).then(this.storeBusts);

    }
  },
    
  created() {
    this.busts = [];
    this.$root.doUpdateItem(this.index, 'characterSpeaking', this.character);
    this.$root.doFetchSprites(this.character).then(this.storeBusts);
  },

  methods: {

    getImageClass(imageUrl) {
      if (!imageUrl) return '';

      const baseClass = 'w-32 h-24 object-cover ring-1 ring-slate-400 rounded-sm';

      if (imageUrl.startsWith('http')) {
        return baseClass;
      }
      if (imageUrl.includes('t_pic_chr010')) {
        return `${baseClass} object_position_center_shoma`;
      }
      // Default fallback
      return `${baseClass} object_position_center`;
    },

    storeBusts(data) {
      const spritesData = data.sprites;
    
      if (Array.isArray(spritesData)) {
        if (spritesData.length > 0 && typeof spritesData[0] === 'string') {
          this.busts = spritesData; // It's ["url1", "url2", ...]
        } else {
          // It's the original format: [{type: "busts", files: {...}}]
          this.busts = spritesData.reduce((busts, group) => {
            const items = group.type == "busts" ? Object.values(group.files) : [];
            return busts.concat(items);
          }, []);
        }
      } else if (typeof spritesData === 'object' && spritesData !== null) {
        // This handles the format where sprites is an object: { "00.png": "url", ... }
        this.busts = Object.values(spritesData);
      } else {
        this.busts = [];
        console.error("Could not parse sprites from data:", data);
      }
    },

    selectSprite(bust) {
      //check if IT IS a url or a direct path to local files
      let url = bust;
      if (bust?.startsWith("http")) {
        url = new URL(bust);
        url.hash = this.filter;
        
      }
      this.$root.doUpdateItem(this.index, 'image', url.toString());
    }
  }
}
</script>

<template>
  <Navbar class="justify-between">
    <Button 
      @click="$root.doSelectItem(null)"
      color="slate" 
      label="&laquo; Back" 
    />

   <input type="text" v-model="extraClass">

    <Select v-model="kind">
      <option value="dialogue">Dialogue</option>
      <option value="bullet">Bullet</option>
      <option value="evidence">Evidence</option>
    </Select>
  </Navbar>
  
  <div class="my-1">
    <ParagraphBlock
      :item="item"
      :index="index" 
      :showOptions="false"
    />
  </div>

  <div v-if="kind == 'dialogue'" class="mx-2 my-1">
    <div class="mb-2 flex flex-row gap-2">
      <Select v-model="character">
        <option disabled>Character</option>
        <option v-for="item of characterList" :value="item.id">
          {{ item.name }}
        </option>
      </Select>

      <Select v-model="filter">
        <option disabled>Image Filter</option>
        <option value="#sprite">Normal</option>
        <option value="#screen">Old Screen</option>
        <option value="#testimony">Testimony</option>
      </Select>
    </div>

    <div class="flex flex-row flex-wrap justify-start">
      <img v-for="bust of busts"
        :key="bust" 
        :src="bust"
        :class="[getImageClass(bust), extraClass]"
        @click="selectSprite(bust)" 
      />
    </div>
  </div>

  <div v-else-if="kind == 'bullet'" class="my-1"></div>
</template>
