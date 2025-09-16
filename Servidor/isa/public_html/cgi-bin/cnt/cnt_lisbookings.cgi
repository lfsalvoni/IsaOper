#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cnt::Config;
use Cnt::Container;
use Cnt::Booking;
use Cnt::Movimiento;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisbookings";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $booking_input	= $param->getparam("id");
### Tipo: Si es popup no genero encabezado de página.
my $tipo				= $param->getparam("tipo");
my $tipo_mov_input		= $param->getparam("tipomov");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglobookings ;
my $cantbookings = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $tipo, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $tipo		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formlisbookings);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			#==== Campo booking
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','booking');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'booking'}	= $campoaux->gethtml();
								
			
			my $v_combo_viajes				= &armoComboViajes('id_viaje');
			$camposform->{'id_viaje'}   	=  $v_combo_viajes->gethtml('Y');
			
			my $v_combo_depot 				=  Std::ComboTabla->new($conexionbd->conexion(),'id_client', 'cnt_clients', 'id_client', 'descripcion', $forminput->getfield('id_client'),'','');
			$camposform->{'id_client'}		= $v_combo_depot->gethtml('Y');
			
			my $v_combo_depot 				=  Std::ComboTabla->new($conexionbd->conexion(),'id_trader', 'cnt_clients', 'id_client', 'descripcion', $forminput->getfield('id_trader'),'','');
			$camposform->{'id_trader'}		= $v_combo_depot->gethtml('Y');
			
			my $v_combo_salida			= &armocombosalida('salida',    $forminput->getfield('salida'));			
			$camposform->{'salida'}    	= $v_combo_salida->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Bookings');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgilisbookings . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{	
			my $salida = $forminput->getfield('salida');
			if ( $tipo eq 'popup') {
				$salida = "PT";
			}	
			$Std::Config::debugging_digikol->ShowOnDebug('Salida: ' . $salida . '  <br>');
		    ($arreglobookings, $cantbookings) = ObtengoInfoBookings($forminput, $tipo);
            if ( $salida eq "PT")
				{$pantalla=&listoBookings($arreglobookings, $cantbookings, $tipo);}
			else  
			    { 
				my $file_name = &ImprimoListadoBookings($arreglobookings, $cantbookings); 
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				}
		}
	else
		{ $pantalla = "Acción Inválida";}
	
	
	if ( $action eq "check"){
	
	    print $pantalla ;

	} else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

		if ($tipo eq "popup")
    		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Bookings');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}

sub armoComboViajes{

	my $campo		= shift;
	my $r_selected	= shift;

	#====================================================================================
	# Traigo todos los viajes
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" cnt_buques.id_buque 	as codigo_buque, ";
	$queryst.=" cnt_buques.nombre 		as nombre_buque, ";
	$queryst.=" cnt_viajes.* ";
	$queryst.="FROM cnt_viajes, ";
	$queryst.="		cnt_buques ";
	$queryst.="WHERE cnt_viajes.id_buque			= cnt_buques.id_buque ";
	$queryst.=" ORDER BY cnt_viajes.id_viaje DESC ";


	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new($campo);

	$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	{
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_viaje'},$arreglooperacion->[$x_operacion]{'nombre_buque'} . " - " . $arreglooperacion->[$x_operacion]{'codigo_viaje'});
	}

	return $combotipo;
}




sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}


sub ImprimoListadoBookings()
{
	my $arregloitems  = shift;
    my $cantitems     = shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "listado_bookings.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
		
	open F_LOG, "> ../../log/generarListadoBookings.log ";
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 5, 20);
	    $worksheet->set_column(1, 1, 50);
	    $worksheet->set_column(2, 2, 40);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'BOOKING', 		$header);
	    $worksheet->write($head_line, 1, 'CLIENTE', 		$header);
		$worksheet->write($head_line, 2, 'VIAJE', 		$header);
		$worksheet->write($head_line, 3, 'CANT. DE CONTENEDORES', 		$header);
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		
		print F_LOG "=================================================================================================\n";
		print F_LOG " Booking : " . $arregloitems->[$x_contenedores]{'booking'} . "\n"; 
		            

		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'booking'} 		,  	$f_text);
		$worksheet->write($rec_line, 1, $arregloitems->[$x_contenedores]->{'desc_client'}	,	$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'desc_buque'} . " - " . $arregloitems->[$x_contenedores]->{'codigo_viaje'}	,   $f_text); 
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'cant_containers'}, $f_text);
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
	   			

		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisbookings.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos


sub ObtengoInfoBookings(){
     my $forminput   	= shift;
	 my $tipo			= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst = "SELECT  ";
	$queryst .= "    b.booking, ";
	$queryst .= "    b.id_client, ";
	$queryst .= "    c.descripcion desc_client, ";
	$queryst .= "    b.id_viaje, ";
	$queryst .= "    v.codigo_viaje, ";
	$queryst .= "    bq.nombre desc_buque, ";
	$queryst .= "   " . $fechaaux->getSqlServerSelect('b.create_date', 'create_date') . " , ";
	$queryst .= "    b.cant_containers ";
	$queryst .= " FROM cnt_clients c, cnt_bookings b ";
	$queryst .= "		left join cnt_viajes v 	ON v.id_viaje 	= b.id_viaje ";
	$queryst .= "		left join cnt_buques bq ON bq.id_buque 	= v.id_buque	";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND  b.id_client 	= c.id_client ";
	if ($forminput->getfield('booking') ne "")
		{$queryst.="  AND b.booking = '" . $forminput->getfield('booking') . "' " ;}
	
	if ($forminput->getfield('id_client') ne "")
		{$queryst.="  AND b.id_client = " . $forminput->getfield('id_client') . " ";}
		
	if ($forminput->getfield('id_trader') ne "")
		{$queryst.="  AND b.id_trader = " . $forminput->getfield('id_trader') . " ";}
		
	if ($forminput->getfield('id_viaje') ne "")
		{$queryst.="  AND b.id_viaje = " . $forminput->getfield('id_viaje') . " ";}

	$queryst.=" ORDER BY b.booking ";
    
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     

sub listoBookings(){
    
    my $arreglobookings  = shift;
    my $cantbookings     = shift;      
	my $es_popup			= shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cant_bookings');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cantidad Total de  Bookings: ' . $cantbookings);
	my $atributos=undef;
	$atributos->{'colspan'}='8';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html .= "</tr><tr>\n";
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Booking
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_booking');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Booking');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_client');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna 
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_viaje');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Viaje');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna 
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cantcont');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Contenedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Creación booking
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_create');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Fecha.Creación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html .= "</tr>\n";
						
		    for (my $x_index=0; $x_index<$cantbookings; $x_index++)
			 {
				my $bookingaux	= Cnt::Booking->new($conexionbd->conexion(), $arreglobookings->[$x_index]{'booking'});
				$listado_html .= "<tr>\n";
				
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$bookingaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	

				#==== Detalle de la Columna Id
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','booking_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglobookings->[$x_index]{'booking'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				#==== Detalle de la Columna Id
				my $content	= 	$arreglobookings->[$x_index]{'desc_client'} ;

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				#==== Detalle de la Columna Viaje
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','viaje_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglobookings->[$x_index]{'desc_buque'} . " " . $arreglobookings->[$x_index]{'codigo_viaje'} );
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Cant. Contenedores
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cantcont_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$arreglobookings->[$x_index]{'cant_containers'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_create_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$arreglobookings->[$x_index]{'create_date'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantbookings == 0)
				{$listado_html = "No hay Bookings.";}
			
	return $listado_html;
		
}
				
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}


1;
