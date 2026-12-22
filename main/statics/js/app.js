function boardgamesApp() {
  const demoGames = [
    {id:"g1",title:"Каркассон",description:"Стройте средневековые города, дороги и монастыри, расширяя общий ландшафт.",min_players:2,max_players:5,duration_minutes:40,difficulty:"easy",genres:["Стратегия","Семейная"],attributes:[{name:"Язык",value:"Русский"},{name:"Возраст",value:"От 7 лет"}],symbol:"sage",symbolText:"К"},
    {id:"g2",title:"Крылья",description:"Создавайте заповедник, привлекайте птиц и комбинируйте их способности.",min_players:1,max_players:5,duration_minutes:70,difficulty:"medium",genres:["Стратегия","Природа"],attributes:[{name:"Язык",value:"Русский"}],symbol:"blue",symbolText:"КР"},
    {id:"g3",title:"7 Чудес",description:"Развивайте одну из великих цивилизаций через строительство и торговлю.",min_players:3,max_players:7,duration_minutes:30,difficulty:"medium",genres:["Карточная","Цивилизация"],attributes:[{name:"Возраст",value:"От 10 лет"}],symbol:"sand",symbolText:"7"},
    {id:"g4",title:"Пандемия",description:"Работайте командой, чтобы остановить распространение четырёх болезней.",min_players:2,max_players:4,duration_minutes:50,difficulty:"medium",genres:["Кооперативная","Стратегия"],attributes:[{name:"Язык",value:"Русский"},{name:"Возраст",value:"От 8 лет"}],symbol:"rose",symbolText:"П"},
    {id:"g5",title:"Азул",description:"Выкладывайте красочные плитки и создавайте узоры дворцовой мозаики.",min_players:2,max_players:4,duration_minutes:35,difficulty:"easy",genres:["Абстрактная","Семейная"],attributes:[{name:"Возраст",value:"От 8 лет"}],symbol:"lilac",symbolText:"А"},
    {id:"g6",title:"Terraforming Mars",description:"Превратите Марс в пригодную для жизни планету, развивая корпорацию.",min_players:1,max_players:5,duration_minutes:120,difficulty:"hard",genres:["Стратегия","Экономическая"],attributes:[{name:"Язык",value:"Русский"},{name:"Возраст",value:"От 12 лет"}],symbol:"peach",symbolText:"TM"},
    {id:"g7",title:"Билет на поезд: Европа",description:"Стройте железнодорожные маршруты между городами Европы.",min_players:2,max_players:5,duration_minutes:60,difficulty:"easy",genres:["Семейная","Стратегия"],attributes:[{name:"Язык",value:"Русский"}],symbol:"blue",symbolText:"Б"},
    {id:"g8",title:"Эверделл",description:"Создавайте город лесных жителей, собирая ресурсы и разыгрывая карты.",min_players:1,max_players:4,duration_minutes:90,difficulty:"medium",genres:["Стратегия","Размещение рабочих"],attributes:[{name:"Возраст",value:"От 13 лет"}],symbol:"sage",symbolText:"Э"}
  ];
  return {
    page:"collection", mobileNavOpen:false, games:demoGames.map(g=>({...g})),
    filters:{q:"",players:"",max_duration:"",difficulty:""},
    formOpen:false,editingId:null,formError:"",detailsGame:null,deleteGame:null,showPicker:false,
    picker:{players:2,max_duration:90},toast:{show:false,message:""},toastTimer:null,
    form:{}, reportItems:[], todayLabel:"",
    init(){document.documentElement.classList.add("alpine-ready");this.todayLabel=new Intl.DateTimeFormat("ru-RU",{day:"numeric",month:"long",weekday:"short"}).format(new Date());this.resetForm();this.loadReport();},
    get filteredGames(){return this.games.filter(g=>{
      const q=this.filters.q.trim().toLocaleLowerCase("ru");
      return (!q||g.title.toLocaleLowerCase("ru").includes(q))
        &&(!this.filters.players||(g.min_players<=Number(this.filters.players)&&g.max_players>=Number(this.filters.players)))
        &&(!this.filters.max_duration||g.duration_minutes<=Number(this.filters.max_duration))
        &&(!this.filters.difficulty||g.difficulty===this.filters.difficulty);
    });},
    get hasFilters(){return Object.values(this.filters).some(v=>v!=="");},
    get genreCount(){return new Set(this.games.flatMap(g=>g.genres)).size;},
    get averageDuration(){return this.games.length?Math.round(this.games.reduce((s,g)=>s+g.duration_minutes,0)/this.games.length):0;},
    get pickerResults(){return this.games.filter(g=>g.min_players<=Number(this.picker.players)&&g.max_players>=Number(this.picker.players)&&g.duration_minutes<=Number(this.picker.max_duration));},
    difficultyLabel(v){return ({easy:"Лёгкая",medium:"Средняя",hard:"Сложная"})[v]||v;},
    resetFilters(){this.filters={q:"",players:"",max_duration:"",difficulty:""};},
    navigate(p){this.page=p;this.mobileNavOpen=false;if(p==="reports")this.loadReport();},
    resetForm(){this.form={title:"",description:"",min_players:2,max_players:4,duration_minutes:60,difficulty:"medium",genresText:"",attributes:[]};this.formError="";},
    openCreate(){this.resetForm();this.editingId=null;this.formOpen=true;},
    openEdit(game){this.detailsGame=null;this.editingId=game.id;this.form={title:game.title,description:game.description,min_players:game.min_players,max_players:game.max_players,duration_minutes:game.duration_minutes,difficulty:game.difficulty,genresText:game.genres.join(", "),attributes:game.attributes.map(a=>({...a}))};this.formError="";this.formOpen=true;},
    closeForm(){this.formOpen=false;this.formError="";},
    addAttribute(){this.form.attributes.push({name:"",value:""});},
    removeAttribute(i){this.form.attributes.splice(i,1);},
    saveGame(){
      if(!this.form.title.trim()){this.formError="Укажите название игры.";return;}
      if(Number(this.form.min_players)<1||Number(this.form.max_players)<Number(this.form.min_players)){this.formError="Проверьте диапазон игроков: максимум не может быть меньше минимума.";return;}
      if(Number(this.form.duration_minutes)<1){this.formError="Продолжительность должна быть больше нуля.";return;}
      const attributes=this.form.attributes.filter(a=>a.name.trim()&&a.value.trim()).map(a=>({name:a.name.trim(),value:a.value.trim()}));
      const genres=[...new Set(this.form.genresText.split(",").map(s=>s.trim()).filter(Boolean))];
      const data={title:this.form.title.trim(),description:this.form.description.trim(),min_players:Number(this.form.min_players),max_players:Number(this.form.max_players),duration_minutes:Number(this.form.duration_minutes),difficulty:this.form.difficulty,genres,attributes};
      if(this.editingId){const idx=this.games.findIndex(g=>g.id===this.editingId);const old=this.games[idx];this.games.splice(idx,1,{...old,...data});this.notify("Изменения сохранены");}
      else {const symbols=["rose","sage","blue","sand","lilac","peach"];this.games.unshift({id:"g"+Date.now(),...data,symbol:symbols[this.games.length%symbols.length],symbolText:data.title.slice(0,2).toUpperCase()});this.notify("Игра добавлена в коллекцию");}
      this.closeForm();this.loadReport();
    },
    openDetails(game){this.detailsGame=game;},
    confirmDelete(game){this.deleteGame=game;},
    removeGame(){if(!this.deleteGame)return;this.games=this.games.filter(g=>g.id!==this.deleteGame.id);this.deleteGame=null;this.notify("Игра удалена из коллекции");this.loadReport();},
    countDifficulty(d){return this.games.filter(g=>g.difficulty===d).length;},
    loadReport(){this.reportItems=["easy","medium","hard"].map(d=>({difficulty:d,count:this.countDifficulty(d)}));},
    notify(message){this.toast.message=message;this.toast.show=true;clearTimeout(this.toastTimer);this.toastTimer=setTimeout(()=>this.toast.show=false,2600);}
  };
}
