"""Curated superset of REAL books. Format: Author | default category | title^year[^category override]; ...
A leading '!' on a title marks a must-include book. The generator picks exactly 500 books from this superset
using per-category quotas (see generate_dataset.py), preferring authors with several titles.
Ancient/classical works carry the year of a commonly held modern edition."""

CATALOG = """
William Shakespeare | PD | !Hamlet^1603; Macbeth^1623; Othello^1622; Romeo and Juliet^1597; King Lear^1608; A Midsummer Night's Dream^1600
George Orwell | F | !Nineteen Eighty-Four^1949; !Animal Farm^1945; Burmese Days^1934; Keep the Aspidistra Flying^1936; Homage to Catalonia^1938^H; Down and Out in Paris and London^1933^B; The Road to Wigan Pier^1937^Po
Leo Tolstoy | F | War and Peace^1869; Anna Karenina^1878; The Death of Ivan Ilyich^1886; Resurrection^1899; A Confession^1882^P
Fyodor Dostoevsky | F | Crime and Punishment^1866; The Brothers Karamazov^1880; The Idiot^1869; Notes from Underground^1864; Demons^1872
Albert Camus | F | The Stranger^1942; The Plague^1947; The Fall^1956; The Myth of Sisyphus^1942^P; The Rebel^1951^P
Jane Austen | F | !Pride and Prejudice^1813; Emma^1815; Sense and Sensibility^1811; Persuasion^1817; Mansfield Park^1814; Northanger Abbey^1817
Charles Dickens | F | Great Expectations^1861; Oliver Twist^1838; A Tale of Two Cities^1859; David Copperfield^1850; Hard Times^1854; Bleak House^1853
R.K. Narayan | F | Malgudi Days^1982; Swami and Friends^1935; !The Guide^1958; The Man-Eater of Malgudi^1961; The Financial Expert^1952; The English Teacher^1945
Ruskin Bond | F | !The Blue Umbrella^1980; The Room on the Roof^1956; A Flight of Pigeons^1980; The Night Train at Deoli^1988; Time Stops at Shamli^1989; Rain in the Mountains^1993^TR
Chetan Bhagat | F | !Five Point Someone^2004; 2 States^2009; One Night @ the Call Center^2005; The 3 Mistakes of My Life^2008; Revolution 2020^2011; Half Girlfriend^2014
Premchand | F | Godaan^1936; Gaban^1931; Nirmala^1927; Rangbhumi^1925
Rabindranath Tagore | F | Gora^1910; The Home and the World^1916; Chokher Bali^1903; !Gitanjali^1910^PD; Stray Birds^1916^PD; The Post Office^1912^PD
Salman Rushdie | F | !Midnight's Children^1981; The Satanic Verses^1988; Shame^1983; The Moor's Last Sigh^1995; Haroun and the Sea of Stories^1990; Joseph Anton^2012^B
Amitav Ghosh | F | The Shadow Lines^1988; The Glass Palace^2000; The Hungry Tide^2004; Sea of Poppies^2008; River of Smoke^2011; The Great Derangement^2016^EN
Jhumpa Lahiri | F | Interpreter of Maladies^1999; !The Namesake^2003; Unaccustomed Earth^2008; The Lowland^2013
Khushwant Singh | F | Train to Pakistan^1956; Delhi^1990; The Company of Women^1999; A History of the Sikhs^1963^H; Truth, Love and a Little Malice^2002^B
Arundhati Roy | F | !The God of Small Things^1997; The Ministry of Utmost Happiness^2017; Azadi^2020^Po; Listening to Grasshoppers^2009^Po
Vikram Seth | F | A Suitable Boy^1993; An Equal Music^1999; The Golden Gate^1986; From Heaven Lake^1983^TR
Anita Desai | F | Clear Light of Day^1980; In Custody^1984; Fasting, Feasting^1999
Rohinton Mistry | F | A Fine Balance^1995; Such a Long Journey^1991; Family Matters^2002
Aravind Adiga | F | !The White Tiger^2008; Between the Assassinations^2008; Last Man in Tower^2011
Sudha Murty | F | Dollar Bahu^2007; Mahashweta^2007; House of Cards^2013; Gently Falls the Bakula^2008
Mulk Raj Anand | F | Untouchable^1935; Coolie^1936; Two Leaves and a Bud^1937
Kiran Desai | F | The Inheritance of Loss^2006; Hullabaloo in the Guava Orchard^1998
Shashi Tharoor | Po | The Great Indian Novel^1989^F; Pax Indica^2012; The Battle of Belonging^2020; An Era of Darkness^2016^H; Why I Am a Hindu^2018^R
Sarat Chandra Chattopadhyay | F | Devdas^1917
Bankim Chandra Chatterjee | F | Anandamath^1882
Bhisham Sahni | F | Tamas^1974
Amrita Pritam | F | Pinjar^1950
Vikram Chandra | F | Sacred Games^2006
Gabriel García Márquez | F | !One Hundred Years of Solitude^1967; Love in the Time of Cholera^1985; Chronicle of a Death Foretold^1981
Franz Kafka | F | The Trial^1925; The Metamorphosis^1915; The Castle^1926
Ernest Hemingway | F | The Old Man and the Sea^1952; A Farewell to Arms^1929; The Sun Also Rises^1926; For Whom the Bell Tolls^1940
John Steinbeck | F | The Grapes of Wrath^1939; Of Mice and Men^1937; East of Eden^1952
Haruki Murakami | F | Norwegian Wood^1987; Kafka on the Shore^2002; 1Q84^2009; The Wind-Up Bird Chronicle^1994
Paulo Coelho | F | !The Alchemist^1988; Eleven Minutes^2003; The Pilgrimage^1987
Khaled Hosseini | F | !The Kite Runner^2003; A Thousand Splendid Suns^2007; And the Mountains Echoed^2013
Chinua Achebe | F | Things Fall Apart^1958; Arrow of God^1964
Chimamanda Ngozi Adichie | F | Half of a Yellow Sun^2006; Americanah^2013; Purple Hibiscus^2003; We Should All Be Feminists^2014^SO
Mark Twain | F | The Adventures of Tom Sawyer^1876; Adventures of Huckleberry Finn^1884; The Innocents Abroad^1869^TR
F. Scott Fitzgerald | F | The Great Gatsby^1925; Tender Is the Night^1934
Victor Hugo | F | Les Misérables^1862; The Hunchback of Notre-Dame^1831
Alexandre Dumas | F | The Count of Monte Cristo^1844; The Three Musketeers^1844
Toni Morrison | F | Beloved^1987; Song of Solomon^1977
Thomas Hardy | F | Tess of the d'Urbervilles^1891; Far from the Madding Crowd^1874; Jude the Obscure^1895
George Eliot | F | Middlemarch^1871; The Mill on the Floss^1860; Silas Marner^1861
Virginia Woolf | F | Mrs Dalloway^1925; To the Lighthouse^1927; Orlando^1928
Oscar Wilde | F | The Picture of Dorian Gray^1890; The Importance of Being Earnest^1895^PD; Lady Windermere's Fan^1892^PD
Aldous Huxley | F | !Brave New World^1932; Island^1962; The Doors of Perception^1954^P
Kazuo Ishiguro | F | Never Let Me Go^2005; The Remains of the Day^1989; Klara and the Sun^2021
William Golding | F | Lord of the Flies^1954; The Inheritors^1955
Joseph Conrad | F | Heart of Darkness^1899; Lord Jim^1900
Robert Louis Stevenson | F | Treasure Island^1883; Strange Case of Dr Jekyll and Mr Hyde^1886; Kidnapped^1886
Charlotte Brontë | F | Jane Eyre^1847; Villette^1853
Hermann Hesse | F | Siddhartha^1922; Steppenwolf^1927; Narcissus and Goldmund^1930
Jorge Luis Borges | F | Ficciones^1944; The Aleph^1949
Italo Calvino | F | If on a Winter's Night a Traveler^1979; Invisible Cities^1972
Milan Kundera | F | The Unbearable Lightness of Being^1984; The Joke^1967
Nikolai Gogol | F | Dead Souls^1842; The Overcoat^1842
Vladimir Nabokov | F | Lolita^1955; Pale Fire^1962
Ayn Rand | F | The Fountainhead^1943; Atlas Shrugged^1957; Anthem^1938
Ken Follett | F | The Pillars of the Earth^1989; Eye of the Needle^1978
Jeffrey Archer | F | Kane and Abel^1979; Not a Penny More, Not a Penny Less^1976; Only Time Will Tell^2011
Sidney Sheldon | F | The Other Side of Midnight^1973; If Tomorrow Comes^1985
Stephen King | F | It^1986; Misery^1987; The Shining^1977
Jean-Paul Sartre | F | Nausea^1938; Being and Nothingness^1943^P; Existentialism Is a Humanism^1946^P
Herman Melville | F | Moby-Dick^1851; Bartleby, the Scrivener^1853
Nathaniel Hawthorne | F | The Scarlet Letter^1850; The House of the Seven Gables^1851
Daphne du Maurier | F | Rebecca^1938; Jamaica Inn^1936
John Green | F | The Fault in Our Stars^2012; Looking for Alaska^2005
Sally Rooney | F | Normal People^2018; Conversations with Friends^2017
Emily Brontë | F | Wuthering Heights^1847
Mary Shelley | F | Frankenstein^1818
Bram Stoker | F | Dracula^1897
Miguel de Cervantes | F | Don Quixote^1605
Boris Pasternak | F | Doctor Zhivago^1957
Mikhail Bulgakov | F | The Master and Margarita^1967
Yann Martel | F | Life of Pi^2001
Markus Zusak | F | The Book Thief^2005
Elena Ferrante | F | My Brilliant Friend^2011
Hilary Mantel | F | Wolf Hall^2009
Shashi Deshpande | F | That Long Silence^1988
Upamanyu Chatterjee | F | English, August^1988
Agatha Christie | M | !Murder on the Orient Express^1934; And Then There Were None^1939; The Murder of Roger Ackroyd^1926; Death on the Nile^1937; The ABC Murders^1936; The Murder at the Vicarage^1930
Arthur Conan Doyle | M | !The Adventures of Sherlock Holmes^1892; The Hound of the Baskervilles^1902; A Study in Scarlet^1887; The Sign of the Four^1890
Dan Brown | M | !The Da Vinci Code^2003; Angels & Demons^2000; Inferno^2013
John Grisham | M | A Time to Kill^1989; The Firm^1991; The Pelican Brief^1992
Gillian Flynn | M | Gone Girl^2012; Sharp Objects^2006
Wilkie Collins | M | The Woman in White^1859; The Moonstone^1868
Stieg Larsson | M | The Girl with the Dragon Tattoo^2005
Keigo Higashino | M | The Devotion of Suspect X^2005
Raymond Chandler | M | The Big Sleep^1939
Dashiell Hammett | M | The Maltese Falcon^1930
Umberto Eco | M | The Name of the Rose^1980
Isaac Asimov | SF | !Foundation^1951; I, Robot^1950; The Caves of Steel^1954
Frank Herbert | SF | !Dune^1965
Douglas Adams | SF | !The Hitchhiker's Guide to the Galaxy^1979
Arthur C. Clarke | SF | 2001: A Space Odyssey^1968; Rendezvous with Rama^1973; Childhood's End^1953
Ray Bradbury | SF | !Fahrenheit 451^1953; The Martian Chronicles^1950
H.G. Wells | SF | The Time Machine^1895; The War of the Worlds^1898
Philip K. Dick | SF | Do Androids Dream of Electric Sheep?^1968
Jules Verne | SF | Twenty Thousand Leagues Under the Seas^1870; Journey to the Center of the Earth^1864
J.K. Rowling | FA | !Harry Potter and the Philosopher's Stone^1997; !Harry Potter and the Chamber of Secrets^1998; !Harry Potter and the Prisoner of Azkaban^1999
J.R.R. Tolkien | FA | !The Hobbit^1937; !The Fellowship of the Ring^1954
Amish Tripathi | FA | !The Immortals of Meluha^2010; The Secret of the Nagas^2011; Sita: Warrior of Mithila^2017
C.S. Lewis | FA | !The Lion, the Witch and the Wardrobe^1950
George R.R. Martin | FA | A Game of Thrones^1996
Ursula K. Le Guin | FA | A Wizard of Earthsea^1968
Terry Pratchett | FA | Guards! Guards!^1989
Anand Neelakantan | FA | Asura: Tale of the Vanquished^2012
Yuval Noah Harari | H | !Sapiens^2011; Homo Deus^2015; 21 Lessons for the 21st Century^2018
Eric Hobsbawm | H | The Age of Revolution^1962; The Age of Capital^1975; The Age of Empire^1987; The Age of Extremes^1994
William Dalrymple | H | The Anarchy^2019; The Last Mughal^2006; White Mughals^2002; Nine Lives^2009^R; In Xanadu^1989^TR; City of Djinns^1993^TR
Ramachandra Guha | H | !India After Gandhi^2007; Makers of Modern India^2010; Gandhi Before India^2013^B; Gandhi: The Years That Changed the World^2018^B; The Unquiet Woods^1989^EN
Romila Thapar | H | Early India^2002; A History of India, Volume 1^1966; The Past as Present^2014; Somanatha^2004
Bipan Chandra | H | India's Struggle for Independence^1988; India Since Independence^1999; Modern India^1971
Jawaharlal Nehru | H | !The Discovery of India^1946; Glimpses of World History^1934; An Autobiography^1936^B
Jared Diamond | H | !Guns, Germs, and Steel^1997; Collapse^2005^EN; The Third Chimpanzee^1991^S
Barbara W. Tuchman | H | The Guns of August^1962; A Distant Mirror^1978
Niall Ferguson | H | Empire^2003; Civilization: The West and the Rest^2011; The Ascent of Money^2008^E
E.H. Carr | H | What Is History?^1961; The Twenty Years' Crisis^1939^Po
Simon Sebag Montefiore | H | Jerusalem: The Biography^2011; The Romanovs^2016
Winston Churchill | H | The Second World War^1948; A History of the English-Speaking Peoples^1956
Sanjeev Sanyal | H | The Ocean of Churn^2016; Land of the Seven Rivers^2012
Manu S. Pillai | H | The Ivory Throne^2015; Rebel Sultans^2018
Pankaj Mishra | H | From the Ruins of Empire^2012; Age of Anger^2017^Po; Butter Chicken in Ludhiana^1995^TR
Howard Zinn | H | A People's History of the United States^1980; You Can't Be Neutral on a Moving Train^1994^B
Will Durant | P | The Story of Philosophy^1926; The Lessons of History^1968^H
Steven Pinker | Ps | The Blank Slate^2002; How the Mind Works^1997; The Better Angels of Our Nature^2011^H; Enlightenment Now^2018^H
Paul Kennedy | H | The Rise and Fall of the Great Powers^1987
William L. Shirer | H | The Rise and Fall of the Third Reich^1960
Mary Beard | H | SPQR^2015
Peter Frankopan | H | The Silk Roads^2015
Yasmin Khan | H | The Great Partition^2007
Urvashi Butalia | H | The Other Side of Silence^1998
Larry Collins | H | Freedom at Midnight^1975
Tony Judt | H | Postwar^2005
Plato | P | The Republic^2003; Symposium^1999; Apology^1997; Phaedo^1993
Friedrich Nietzsche | P | !Thus Spoke Zarathustra^1883; Beyond Good and Evil^1886; The Birth of Tragedy^1872; On the Genealogy of Morality^1887
Bertrand Russell | P | The Problems of Philosophy^1912; A History of Western Philosophy^1945; Why I Am Not a Christian^1927^R; The Conquest of Happiness^1930^SH; In Praise of Idleness^1935
Seneca | P | Letters from a Stoic^1969; On the Shortness of Life^1997
Epictetus | P | Enchiridion^1983; The Art of Living^1994
Immanuel Kant | P | Critique of Pure Reason^1781; Groundwork of the Metaphysics of Morals^1785
Arthur Schopenhauer | P | The World as Will and Representation^1818; On the Suffering of the World^1851
Søren Kierkegaard | P | Fear and Trembling^1843; The Sickness Unto Death^1849
René Descartes | P | Meditations on First Philosophy^1641; Discourse on Method^1637
John Stuart Mill | P | On Liberty^1859; Utilitarianism^1861; The Subjection of Women^1869^SO
Michael Sandel | P | Justice^2009; What Money Can't Buy^2012^E; The Tyranny of Merit^2020^Po
Ludwig Wittgenstein | P | Tractatus Logico-Philosophicus^1921; Philosophical Investigations^1953
Michel Foucault | P | Discipline and Punish^1975; The Order of Things^1966; Madness and Civilization^1961
Alan Watts | P | The Wisdom of Insecurity^1951; The Way of Zen^1957^R
Jiddu Krishnamurti | P | Freedom from the Known^1969; The First and Last Freedom^1954
Alain de Botton | P | The Consolations of Philosophy^2000; Status Anxiety^2004; The Architecture of Happiness^2006^AR
Aristotle | P | Nicomachean Ethics^2004; Politics^1981^Po; Poetics^1996^PD
Marcus Aurelius | P | !Meditations^2002
Confucius | P | The Analects^1979
Lao Tzu | P | Tao Te Ching^1997
Sun Tzu | P | The Art of War^1971
David Hume | P | An Enquiry Concerning Human Understanding^1748
Karl Popper | P | The Open Society and Its Enemies^1945; The Logic of Scientific Discovery^1959^S
Jostein Gaarder | P | Sophie's World^1991
John Rawls | P | A Theory of Justice^1971
Amartya Sen | E | !Development as Freedom^1999; Poverty and Famines^1981; The Argumentative Indian^2005^H; The Idea of Justice^2009^P; Identity and Violence^2006^SO; Home in the World^2021^B
Abhijit V. Banerjee | E | !Poor Economics^2011; Good Economics for Hard Times^2019
Joseph Stiglitz | E | Globalization and Its Discontents^2002; The Price of Inequality^2012; Making Globalization Work^2006; Freefall^2010
Thomas Piketty | E | Capital in the Twenty-First Century^2013; Capital and Ideology^2019
Adam Smith | E | The Wealth of Nations^1776; The Theory of Moral Sentiments^1759
John Maynard Keynes | E | The General Theory of Employment, Interest and Money^1936; The Economic Consequences of the Peace^1919; Essays in Persuasion^1931
Karl Marx | E | Capital, Volume I^1867; The Communist Manifesto^1848^Po; The Eighteenth Brumaire of Louis Bonaparte^1852^H
Milton Friedman | E | Capitalism and Freedom^1962; Free to Choose^1980
Friedrich Hayek | E | The Road to Serfdom^1944; The Constitution of Liberty^1960^Po
Richard Thaler | E | Misbehaving^2015; Nudge^2008
Steven Levitt | E | Freakonomics^2005; SuperFreakonomics^2009; Think Like a Freak^2014
Raghuram Rajan | E | I Do What I Do^2017; Fault Lines^2010; The Third Pillar^2019
Daron Acemoglu | E | !Why Nations Fail^2012; The Narrow Corridor^2019^Po; Power and Progress^2023
Jagdish Bhagwati | E | In Defense of Globalization^2004; Why Growth Matters^2013
Arvind Panagariya | E | India: The Emerging Giant^2008; India Unlimited^2020
Kaushik Basu | E | The Republic of Beliefs^2018; Beyond the Invisible Hand^2010
Ha-Joon Chang | E | 23 Things They Don't Tell You About Capitalism^2010; Bad Samaritans^2007; Kicking Away the Ladder^2002; Economics: The User's Guide^2014
Paul Krugman | E | The Return of Depression Economics^1999; The Conscience of a Liberal^2007^Po; End This Depression Now!^2012
Muhammad Yunus | E | Banker to the Poor^1999; Creating a World Without Poverty^2007
Jeffrey Sachs | E | The End of Poverty^2005; Common Wealth^2008
Dani Rodrik | E | The Globalization Paradox^2011; Straight Talk on Trade^2017
Michael Lewis | E | The Big Short^2010; Liar's Poker^1989; Moneyball^2003; Flash Boys^2014
Robert J. Shiller | E | Irrational Exuberance^2000; Narrative Economics^2019
Yanis Varoufakis | E | Talking to My Daughter About the Economy^2017; The Global Minotaur^2011
Mariana Mazzucato | E | The Value of Everything^2018; The Entrepreneurial State^2013
Thomas L. Friedman | E | The World Is Flat^2005; The Lexus and the Olive Tree^1999; Hot, Flat, and Crowded^2008^EN
Nassim Nicholas Taleb | E | !The Black Swan^2007; Antifragile^2012; Fooled by Randomness^2001; Skin in the Game^2018
Naomi Klein | EN | This Changes Everything^2014; The Shock Doctrine^2007^E
Angus Deaton | E | The Great Escape^2013
Branko Milanovic | E | Global Inequality^2016
Ben Bernanke | E | The Courage to Act^2015
Nandan Nilekani | E | Imagining India^2008
Morgan Housel | E | The Psychology of Money^2020
E.F. Schumacher | E | Small Is Beautiful^1973
Daniel Kahneman | Ps | !Thinking, Fast and Slow^2011; Noise^2021
Viktor Frankl | Ps | !Man's Search for Meaning^1946; The Will to Meaning^1969
Sigmund Freud | Ps | The Interpretation of Dreams^1899; Civilization and Its Discontents^1930; The Psychopathology of Everyday Life^1901
Carl Jung | Ps | Man and His Symbols^1964; Memories, Dreams, Reflections^1962^B; Modern Man in Search of a Soul^1933
Malcolm Gladwell | Ps | Blink^2005; Outliers^2008; The Tipping Point^2000; David and Goliath^2013; What the Dog Saw^2009
Robert Cialdini | Ps | Influence^1984; Pre-Suasion^2016
Daniel Goleman | Ps | Emotional Intelligence^1995; Focus^2013
Jonathan Haidt | Ps | The Happiness Hypothesis^2006; The Righteous Mind^2012
Dan Ariely | Ps | Predictably Irrational^2008; The Upside of Irrationality^2010
Martin Seligman | Ps | Learned Optimism^1990; Authentic Happiness^2002; Flourish^2011
Abraham Maslow | Ps | Motivation and Personality^1954; Toward a Psychology of Being^1962
Erich Fromm | Ps | The Art of Loving^1956; Escape from Freedom^1941; To Have or To Be?^1976
Charles Duhigg | Ps | The Power of Habit^2012; Smarter Faster Better^2016
B.F. Skinner | Ps | Beyond Freedom and Dignity^1971; Walden Two^1948^F
Sudhir Kakar | Ps | The Inner World^1978; The Indians^2007^SO
Carol Dweck | Ps | Mindset^2006
Angela Duckworth | Ps | Grit^2016
Susan Cain | Ps | Quiet^2012
Mihaly Csikszentmihalyi | Ps | Flow^1990
Bessel van der Kolk | Ps | The Body Keeps the Score^2014
M. Scott Peck | Ps | The Road Less Traveled^1978
Stephen Hawking | S | !A Brief History of Time^1988; The Universe in a Nutshell^2001; Brief Answers to the Big Questions^2018; The Grand Design^2010
Carl Sagan | S | !Cosmos^1980; Pale Blue Dot^1994; The Demon-Haunted World^1995; The Dragons of Eden^1977; Contact^1985^SF
Richard Dawkins | S | The Selfish Gene^1976; The Blind Watchmaker^1986; The Greatest Show on Earth^2009; The God Delusion^2006^R
Charles Darwin | S | On the Origin of Species^1859; The Descent of Man^1871; The Voyage of the Beagle^1839^TR
Richard Feynman | S | Surely You're Joking, Mr. Feynman!^1985; The Feynman Lectures on Physics^1964; QED^1985; What Do You Care What Other People Think?^1988^B
Brian Greene | S | The Elegant Universe^1999; The Fabric of the Cosmos^2004; Until the End of Time^2020
Neil deGrasse Tyson | S | Astrophysics for People in a Hurry^2017; Death by Black Hole^2007
Siddhartha Mukherjee | S | The Emperor of All Maladies^2010; The Gene^2016; The Song of the Cell^2022
Michio Kaku | S | Physics of the Impossible^2008; Hyperspace^1994; The Future of the Mind^2014
Stephen Jay Gould | S | The Mismeasure of Man^1981; Wonderful Life^1989
Albert Einstein | S | Relativity: The Special and the General Theory^1916; Ideas and Opinions^1954; The World as I See It^1934
Carlo Rovelli | S | Seven Brief Lessons on Physics^2014; The Order of Time^2017; Helgoland^2020
Oliver Sacks | S | The Man Who Mistook His Wife for a Hat^1985; Awakenings^1973; Musicophilia^2007
James Gleick | S | Chaos^1987; The Information^2011; Genius^1992^B
E.O. Wilson | S | Consilience^1998; The Social Conquest of Earth^2012
Jayant Narlikar | S | The Lighter Side of Gravity^1982; The Scientific Edge^2003
Bill Bryson | TR | Notes from a Small Island^1995; A Walk in the Woods^1998; Neither Here Nor There^1991; A Short History of Nearly Everything^2003^S; The Body^2019^HF
Rebecca Skloot | S | The Immortal Life of Henrietta Lacks^2010
Erwin Schrödinger | S | What Is Life?^1944
Werner Heisenberg | S | Physics and Philosophy^1958
Lawrence Krauss | S | A Universe from Nothing^2012
Douglas Hofstadter | S | Gödel, Escher, Bach^1979
Roger Penrose | S | The Emperor's New Mind^1989
A.P.J. Abdul Kalam | B | !Wings of Fire^1999; Turning Points^2012; My Journey^2013; Ignited Minds^2002^SH; India 2020^1998^E
Walter Isaacson | B | Steve Jobs^2011; Einstein: His Life and Universe^2007; Leonardo da Vinci^2017; Benjamin Franklin: An American Life^2003; The Innovators^2014^T
Barack Obama | B | A Promised Land^2020; Dreams from My Father^1995
Rajmohan Gandhi | B | Patel: A Life^1990; Gandhi: The Man, His People and the Empire^2006
Vinay Sitapati | B | Half-Lion^2016; Jugalbandi^2020^Po
Michelle Obama | B | Becoming^2018; The Light We Carry^2022
Malala Yousafzai | B | I Am Malala^2013; We Are Displaced^2019
Maya Angelou | B | I Know Why the Caged Bird Sings^1969; Mom & Me & Mom^2013
M.K. Gandhi | B | The Story of My Experiments with Truth^1927; Hind Swaraj^1909^Po; Satyagraha in South Africa^1928^H
B.R. Ambedkar | Po | Annihilation of Caste^1936; Who Were the Shudras?^1946^H; The Buddha and His Dhamma^1957^R; Thoughts on Linguistic States^1955
Nelson Mandela | B | Long Walk to Freedom^1994
Anne Frank | B | The Diary of a Young Girl^1947
Benjamin Franklin | B | The Autobiography of Benjamin Franklin^1791
Sachin Tendulkar | B | Playing It My Way^2014
Phil Knight | B | Shoe Dog^2016
Trevor Noah | B | Born a Crime^2016
Helen Keller | B | The Story of My Life^1903
Malcolm X | B | The Autobiography of Malcolm X^1965
Milkha Singh | B | The Race of My Life^2013
Robert Kanigel | B | The Man Who Knew Infinity^1991
Sylvia Nasar | B | A Beautiful Mind^1998
Ashlee Vance | B | Elon Musk^2015
Nikola Tesla | B | My Inventions^1919
Niccolò Machiavelli | Po | The Prince^1532; Discourses on Livy^1531
Thomas Hobbes | Po | Leviathan^1651
John Locke | Po | Two Treatises of Government^1689; An Essay Concerning Human Understanding^1689^P
Jean-Jacques Rousseau | Po | The Social Contract^1762; Confessions^1782^B
Francis Fukuyama | Po | The End of History and the Last Man^1992; Political Order and Political Decay^2014; Identity^2018
Noam Chomsky | Po | Manufacturing Consent^1988; Hegemony or Survival^2003; Understanding Power^2002; Who Rules the World?^2016
Edward Said | Po | Orientalism^1978; Culture and Imperialism^1993
Henry Kissinger | Po | Diplomacy^1994; World Order^2014; On China^2011
Hannah Arendt | Po | The Origins of Totalitarianism^1951; The Human Condition^1958^P; Eichmann in Jerusalem^1963^H
Sunil Khilnani | Po | The Idea of India^1997; Incarnations^2016^H
Alexis de Tocqueville | Po | Democracy in America^1835
Samuel P. Huntington | Po | The Clash of Civilizations^1996
Benedict Anderson | Po | Imagined Communities^1983
Pratap Bhanu Mehta | Po | The Burden of Democracy^2003
S. Jaishankar | Po | The India Way^2020
Christophe Jaffrelot | Po | Modi's India^2021
Yascha Mounk | Po | The People vs. Democracy^2018
Steven Levitsky | Po | How Democracies Die^2018
Robert Dahl | Po | On Democracy^1998
Gene Sharp | Po | From Dictatorship to Democracy^1993
Ashutosh Varshney | Po | Battles Half Won^2013
Kautilya | Po | The Arthashastra^1992
Dale Carnegie | SH | !How to Win Friends and Influence People^1936; How to Stop Worrying and Start Living^1948
Stephen R. Covey | SH | !The 7 Habits of Highly Effective People^1989; The 8th Habit^2004
Robin Sharma | SH | The Monk Who Sold His Ferrari^1997; The 5 AM Club^2018; The Leader Who Had No Title^2010
Cal Newport | SH | Deep Work^2016; So Good They Can't Ignore You^2012; Digital Minimalism^2019
Ryan Holiday | SH | The Obstacle Is the Way^2014; Ego Is the Enemy^2016; Stillness Is the Key^2019
Eckhart Tolle | SH | The Power of Now^1997; A New Earth^2005
Mark Manson | SH | The Subtle Art of Not Giving a F*ck^2016; Everything Is F*cked^2019
Tim Ferriss | SH | The 4-Hour Workweek^2007; Tools of Titans^2016
Brené Brown | SH | The Gifts of Imperfection^2010; Daring Greatly^2012
Deepak Chopra | SH | The Seven Spiritual Laws of Success^1994; Ageless Body, Timeless Mind^1993^HF
James Clear | SH | !Atomic Habits^2018
Napoleon Hill | SH | Think and Grow Rich^1937
Rhonda Byrne | SH | The Secret^2006
Robert Kiyosaki | SH | !Rich Dad Poor Dad^1997
Norman Vincent Peale | SH | The Power of Positive Thinking^1952
Héctor García | SH | Ikigai^2016
Shiv Khera | SH | You Can Win^1998
Gaur Gopal Das | SH | Life's Amazing Secrets^2018
Jay Shetty | SH | Think Like a Monk^2020
Rolf Dobelli | SH | The Art of Thinking Clearly^2011
Brian W. Kernighan | T | The C Programming Language^1978; The Unix Programming Environment^1984
Robert C. Martin | T | Clean Code^2008; Clean Architecture^2017
Andrew S. Tanenbaum | T | Modern Operating Systems^1992; Computer Networks^1981
Abraham Silberschatz | T | Database System Concepts^1986; Operating System Concepts^1983
Stuart Russell | T | Artificial Intelligence: A Modern Approach^1995; Human Compatible^2019
Ben Forta | T | MySQL Crash Course^2005; Sams Teach Yourself SQL in 10 Minutes^1999
Ray Kurzweil | T | The Singularity Is Near^2005; How to Create a Mind^2012
Nicholas Carr | T | The Shallows^2010; The Big Switch^2008
Alan Beaulieu | T | Learning SQL^2005
Wes McKinney | T | Python for Data Analysis^2011
Al Sweigart | T | Automate the Boring Stuff with Python^2015
Eric Matthes | T | Python Crash Course^2015
Martin Kleppmann | T | Designing Data-Intensive Applications^2017
Thomas H. Cormen | T | Introduction to Algorithms^1990
Andrew Hunt | T | The Pragmatic Programmer^1999
Fred Brooks | T | The Mythical Man-Month^1975
Donald Knuth | T | The Art of Computer Programming^1968
Ian Goodfellow | T | Deep Learning^2016
Aurélien Géron | T | Hands-On Machine Learning with Scikit-Learn and TensorFlow^2017
Nick Bostrom | T | Superintelligence^2014
Max Tegmark | T | Life 3.0^2017
Kai-Fu Lee | T | AI Superpowers^2018
Cathy O'Neil | T | Weapons of Math Destruction^2016
Shoshana Zuboff | T | The Age of Surveillance Capitalism^2019
Kevin Kelly | T | The Inevitable^2016
Erik Brynjolfsson | T | The Second Machine Age^2014
Paul Theroux | TR | The Great Railway Bazaar^1975; Ghost Train to the Eastern Star^2008; The Old Patagonian Express^1979
Pico Iyer | TR | Video Night in Kathmandu^1988; The Global Soul^2000
Bruce Chatwin | TR | In Patagonia^1977; The Songlines^1987
Jon Krakauer | TR | Into the Wild^1996; Into Thin Air^1997
Robert Byron | TR | The Road to Oxiana^1937
Rolf Potts | TR | Vagabonding^2002
Peter Hessler | TR | River Town^2001
Samanth Subramanian | TR | Following Fish^2010
Tim Marshall | G | !Prisoners of Geography^2015; Divided^2018; The Power of Geography^2021
Simon Winchester | G | Krakatoa^2003; The Map That Changed the World^2001; Atlantic^2010
Robert D. Kaplan | G | The Revenge of Geography^2012; Monsoon^2010
Peter Zeihan | G | The Accidental Superpower^2014
Dava Sobel | G | Longitude^1995
Diana L. Eck | G | India: A Sacred Geography^2012
Rachel Carson | EN | !Silent Spring^1962; The Sea Around Us^1951
Elizabeth Kolbert | EN | The Sixth Extinction^2014; Field Notes from a Catastrophe^2006
Vandana Shiva | EN | Staying Alive^1988; Earth Democracy^2005
David Attenborough | EN | A Life on Our Planet^2020; Life on Earth^1979
Bill McKibben | EN | The End of Nature^1989
Peter Drucker | BM | The Effective Executive^1967; Management^1973; The Practice of Management^1954
Jim Collins | BM | Good to Great^2001; Built to Last^1994
Simon Sinek | BM | Start with Why^2009; Leaders Eat Last^2014
Eric Ries | BM | The Lean Startup^2011
Clayton Christensen | BM | The Innovator's Dilemma^1997
Peter Thiel | BM | Zero to One^2014
Ben Horowitz | BM | The Hard Thing About Hard Things^2014
Simon Singh | MA | Fermat's Last Theorem^1997; The Code Book^1999; The Simpsons and Their Mathematical Secrets^2013
Ian Stewart | MA | In Pursuit of the Unknown^2012; Letters to a Young Mathematician^2006
G.H. Hardy | MA | A Mathematician's Apology^1940
Marcus du Sautoy | MA | The Music of the Primes^2003
Steven Strogatz | MA | The Joy of x^2012
bell hooks | SO | Feminism Is for Everybody^2000; All About Love^2000; Ain't I a Woman?^1981
Isabel Wilkerson | SO | Caste^2020; The Warmth of Other Suns^2010
Simone de Beauvoir | SO | The Second Sex^1949; The Ethics of Ambiguity^1947^P
Max Weber | SO | The Protestant Ethic and the Spirit of Capitalism^1905
M.N. Srinivas | SO | Social Change in Modern India^1966
Betty Friedan | SO | The Feminine Mystique^1963
Erving Goffman | SO | The Presentation of Self in Everyday Life^1956
Thorstein Veblen | SO | The Theory of the Leisure Class^1899
Robert Putnam | SO | Bowling Alone^2000
Pierre Bourdieu | SO | Distinction^1979
Eknath Easwaran | R | !The Bhagavad Gita^1985; Passage Meditation^1978
Swami Vivekananda | R | Raja Yoga^1896; Karma Yoga^1896; Jnana Yoga^1899
Devdutt Pattanaik | R | Jaya^2010; My Gita^2015; Sita^2013
Thich Nhat Hanh | R | Peace Is Every Step^1991; The Miracle of Mindfulness^1975
Karen Armstrong | R | A History of God^1993; The Battle for God^2000
Sarvepalli Radhakrishnan | R | The Hindu View of Life^1926; Indian Philosophy^1923^P
Paramahansa Yogananda | R | Autobiography of a Yogi^1946
Sadhguru | R | Inner Engineering^2016
Dalai Lama | R | The Art of Happiness^1998
E.H. Gombrich | AR | The Story of Art^1950
John Berger | AR | Ways of Seeing^1972
Don Norman | AR | The Design of Everyday Things^1988
Betty Edwards | AR | Drawing on the Right Side of the Brain^1979
Michael Pollan | HF | In Defense of Food^2008; The Omnivore's Dilemma^2006
Rujuta Diwekar | HF | Don't Lose Your Mind, Lose Your Weight^2009; Women and the Weight Loss Tamasha^2015
Atul Gawande | HF | Being Mortal^2014; The Checklist Manifesto^2009; Complications^2002
B.K.S. Iyengar | HF | Light on Yoga^1966
Peter Attia | HF | Outlive^2023
Matthew Walker | HF | Why We Sleep^2017
Sarojini Naidu | PD | The Golden Threshold^1905; The Bird of Time^1912
Rupi Kaur | PD | Milk and Honey^2014; The Sun and Her Flowers^2017
Arthur Miller | PD | Death of a Salesman^1949; The Crucible^1953
George Bernard Shaw | PD | Pygmalion^1913; Man and Superman^1903
Anton Chekhov | PD | The Cherry Orchard^1904; Uncle Vanya^1899; The Seagull^1896
Pablo Neruda | PD | Twenty Love Poems and a Song of Despair^1924
Harivansh Rai Bachchan | PD | Madhushala^1935
Robert Frost | PD | North of Boston^1914
Samuel Beckett | PD | Waiting for Godot^1952
"""
